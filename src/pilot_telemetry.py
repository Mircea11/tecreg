"""Private local operational database; no content, raw IPs or credentials."""
import os
import sqlite3
import time
from pathlib import Path
from contextlib import contextmanager
import argparse
import json

DAY=86400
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
    def reserve(self,session,tier,route,now=None):
        now=time.time() if now is None else now
        limit,interval,docs=(30,15,5) if tier=="trusted" else (5,120,1)
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            c.execute("DELETE FROM reservations WHERE ts<?",(now-DAY,))
            rows=c.execute("SELECT ts,route FROM reservations WHERE session=? ORDER BY ts",(session,)).fetchall()
            count=c.execute("SELECT count(*) FROM reservations WHERE ts>?",(now-3600,)).fetchone()[0]
            if count>=30: return "Hourly service limit reached; try later.",3600
            if len(rows)>=limit: return "Daily trial limit reached.",max(1,int(rows[0][0]+DAY-now)+1)
            if route=="/api/assess/sources" and sum(r[1]==route for r in rows)>=docs:
                return "Daily document limit reached.",DAY
            if rows and now-rows[-1][0]<interval:
                return "Please wait before the next AI request.",max(1,int(interval-now+rows[-1][0])+1)
            c.execute("INSERT INTO reservations VALUES (?,?,?)",(now,session,route))
        return None
    def record(self,session,tier,route,method,status,elapsed_ms,received_bytes):
        now=time.time()
        with self.db() as c:
            c.execute("DELETE FROM events WHERE ts<?",(now-30*DAY,))
            c.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?)",(now,session,tier,route,method,status,elapsed_ms,received_bytes))
    def report(self,hours=24):
        since=time.time()-hours*3600
        with self.db() as c:
            c.execute("DELETE FROM events WHERE ts<?",(time.time()-30*DAY,))
            totals=c.execute("SELECT count(*),count(DISTINCT NULLIF(session,'')),sum(status=429),sum(status>=500),sum(received_bytes) FROM events WHERE ts>=?",(since,)).fetchone()
            rows=c.execute("SELECT route,status,count(*),round(avg(elapsed_ms)),max(elapsed_ms) FROM events WHERE ts>=? GROUP BY route,status ORDER BY route,status",(since,)).fetchall()
            admitted=c.execute("SELECT route,count(*) FROM reservations WHERE ts>=? GROUP BY route",(max(since,time.time()-DAY),)).fetchall()
        return {"hours":hours,"requests":totals[0],"observed_sessions":totals[1],"rate_or_busy_rejections":totals[2] or 0,"server_errors":totals[3] or 0,"request_bytes":totals[4] or 0,"admitted_last_24h_or_less":dict(admitted),"by_route_and_status":[dict(zip(("route","status","count","mean_ms","max_ms"),r)) for r in rows],"scope":"Gateway traffic only; session counts are not people; retention 30 days."}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--hours",type=int,default=24)
    p.add_argument("--db")
    args=p.parse_args()
    print(json.dumps(Telemetry(args.db).report(args.hours),indent=2))
