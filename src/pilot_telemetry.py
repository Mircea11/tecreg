"""Private local operational database; no content, raw IPs or credentials."""
import os
import hashlib
import hmac
import ipaddress
import secrets
import sqlite3
import time
from pathlib import Path
from contextlib import contextmanager
import argparse
import json

DAY=86400
ASK_DAY=65
ASSESS_DAY=13
DOC_DAY=3
EXPENSIVE={"/api/ask","/api/assess/intake","/api/assess/report","/api/assess/sources"}

class Telemetry:
    def __init__(self,path=None):
        self.path=Path(path or os.environ.get("TECREG_PILOT_DB",str(Path.home()/".local/state/tecreg/pilot.sqlite3")))
        self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        fd=os.open(self.path,os.O_CREAT|os.O_RDWR,0o600)
        os.close(fd)
        self.path.chmod(0o600)
        with self.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS events (
              ts REAL NOT NULL, session TEXT NOT NULL, tier TEXT NOT NULL,
              route TEXT NOT NULL, method TEXT NOT NULL, status INTEGER NOT NULL,
              elapsed_ms INTEGER NOT NULL, received_bytes INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS reservations (
              ts REAL NOT NULL, session TEXT NOT NULL, route TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS events_ts ON events(ts);
            CREATE INDEX IF NOT EXISTS reservations_ts ON reservations(ts);
            CREATE INDEX IF NOT EXISTS reservations_session ON reservations(session,ts);
            """)
            for table in ("events","reservations"):
                if "ip_key" not in {r[1] for r in c.execute("PRAGMA table_info("+table+")")}:
                    c.execute("ALTER TABLE "+table+" ADD COLUMN ip_key TEXT NOT NULL DEFAULT ''")
            c.execute("CREATE INDEX IF NOT EXISTS reservations_ip ON reservations(ip_key,ts)")
        key_path=self.path.with_suffix(".ipkey")
        try:
            fd=os.open(key_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(fd,"wb") as stream:
                stream.write(secrets.token_bytes(32))
        key_path.chmod(0o600)
        self.secret=key_path.read_bytes()
        if len(self.secret)!=32:
            raise RuntimeError("Invalid pilot IP pseudonym key.")
    def ip_key(self,address):
        ip=ipaddress.ip_address(address)
        if isinstance(ip,ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip=ip.ipv4_mapped
        group=str(ipaddress.ip_network(str(ip)+"/64",strict=False)) if ip.version==6 else str(ip)
        return hmac.new(self.secret,group.encode(),hashlib.sha256).hexdigest()
    @contextmanager
    def db(self):
        c=sqlite3.connect(self.path,timeout=5)
        try:
            yield c
            c.commit()
        except BaseException:
            c.rollback()
            raise
        finally:
            c.close()
    def reserve(self,session,tier,route,now=None,ip_key=""):
        now=time.time() if now is None else now
        # Reports reuse an intake. They still pass through the model queue.
        if route=="/api/assess/report":
            return None
        checks=[("ASK",ASK_DAY,("/api/ask",))] if route=="/api/ask" else [
            ("ASSESS intake",ASSESS_DAY,("/api/assess/intake","/api/assess/sources"))]
        if route=="/api/assess/sources":
            checks.append(("Document",DOC_DAY,(route,)))
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            c.execute("DELETE FROM reservations WHERE ts<=?",(now-DAY,))
            groups=[c.execute("SELECT ts,route FROM reservations WHERE session=? ORDER BY ts",(session,)).fetchall()]
            if ip_key:
                groups.append(c.execute("SELECT ts,route FROM reservations WHERE ip_key=? ORDER BY ts",(ip_key,)).fetchall())
            for group in groups:
                for name,limit,routes in checks:
                    times=[ts for ts,r in group if r in routes]
                    if len(times)>=limit:
                        retry=max(1,int(times[-limit]+DAY-now+0.999999))
                        return f"{name} limit reached ({limit} per 24 hours). Try again in {(retry+59)//60} min.",retry
            c.execute("INSERT INTO reservations(ts,session,route,ip_key) VALUES (?,?,?,?)",(now,session,route,ip_key))
        return None
    def record(self,session,tier,route,method,status,elapsed_ms,received_bytes,ip_key=""):
        now=time.time()
        with self.db() as c:
            c.execute("DELETE FROM events WHERE ts<?",(now-30*DAY,))
            c.execute("INSERT INTO events(ts,session,tier,route,method,status,elapsed_ms,received_bytes,ip_key) VALUES (?,?,?,?,?,?,?,?,?)",(now,session,tier,route,method,status,elapsed_ms,received_bytes,ip_key))
    def report(self,hours=24):
        since=time.time()-hours*3600
        with self.db() as c:
            c.execute("DELETE FROM events WHERE ts<?",(time.time()-30*DAY,))
            totals=c.execute("SELECT count(*),count(DISTINCT NULLIF(session,'')),sum(status=429),sum(status>=500),sum(received_bytes),count(DISTINCT NULLIF(ip_key,'')) FROM events WHERE ts>=?",(since,)).fetchone()
            rows=c.execute("SELECT route,status,count(*),round(avg(elapsed_ms)),max(elapsed_ms) FROM events WHERE ts>=? GROUP BY route,status ORDER BY route,status",(since,)).fetchall()
            admitted=c.execute("SELECT route,count(*) FROM reservations WHERE ts>=? GROUP BY route",(max(since,time.time()-DAY),)).fetchall()
        return {"hours":hours,"requests":totals[0],"observed_sessions":totals[1],"observed_ip_groups":totals[5],"rate_or_busy_rejections":totals[2] or 0,"server_errors":totals[3] or 0,"request_bytes":totals[4] or 0,"admitted_last_24h_or_less":dict(admitted),"by_route_and_status":[dict(zip(("route","status","count","mean_ms","max_ms"),r)) for r in rows],"scope":"Gateway traffic only; session and IP-group counts are not people; retention 30 days."}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--hours",type=int,default=24)
    p.add_argument("--db")
    args=p.parse_args()
    print(json.dumps(Telemetry(args.db).report(args.hours),indent=2))
