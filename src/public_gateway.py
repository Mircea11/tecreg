"""Single-worker pilot gateway. Bind only to loopback; terminate TLS at tunnel."""
import asyncio
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from collections import deque
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import Response, JSONResponse, RedirectResponse

from pilot_telemetry import Telemetry, EXPENSIVE, ASK_DAY, ASSESS_DAY, DOC_DAY

MAX_WAITING = 5
RETRY_SECONDS = 30

UPSTREAM = "http://127.0.0.1:8002"
MAX_BODY = 1_000_000
PUBLIC_ORIGINS = {"https://tecreg.eu", "https://www.tecreg.eu"}
PAGES = {"/", "/workspace.html", "/assess.html", "/style.css", "/assets/hero-europe-night.jpg"}
READ = PAGES | {"/api/assess/schema"}
POST = {"/api/ask", "/api/assess/intake", "/api/assess/route", "/api/assess/report", "/api/assess/sources"}
COOKIE = "tecreg_trial"
PUBLIC_DOC_CHARS = 5000

@asynccontextmanager
async def lifespan(app):
    password = os.environ.get("TECREG_PILOT_PASSWORD", "")
    mode = os.environ.get("TECREG_ACCESS_MODE", "open")
    if mode not in {"open","hybrid","restricted"}:
        raise RuntimeError("Unknown TECREG_ACCESS_MODE.")
    if mode != "open" and len(password) < 16:
        raise RuntimeError("Set TECREG_PILOT_PASSWORD (at least 16 characters).")
    app.state.password = password if mode != "open" else ""
    app.state.mode = mode
    # Enable only behind a verified, header-overwriting loopback proxy.
    app.state.trust_proxy_ip = os.environ.get("TECREG_TRUST_PROXY_IP","0") == "1"
    app.state.slot = asyncio.Lock()
    app.state.admitted = 0
    app.state.recent = deque()
    app.state.telemetry = Telemetry()
    app.state.public_documents = os.environ.get("TECREG_PUBLIC_DOCUMENTS","0") == "1"
    app.state.public_origins = {x.strip() for x in os.environ.get("TECREG_APP_ORIGINS","https://app.tecreg.eu").split(",") if x.strip()}
    upstream=os.environ.get("TECREG_PILOT_UPSTREAM",UPSTREAM)
    if upstream not in {"http://127.0.0.1:8002","http://127.0.0.1:8003"}:
        raise RuntimeError("Pilot upstream must be a permitted loopback API.")
    async with httpx.AsyncClient(base_url=upstream, timeout=httpx.Timeout(300,connect=3), trust_env=False) as client:
        app.state.client = client
        yield

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)

def headers():
    return {"Cache-Control":"no-store", "X-Content-Type-Options":"nosniff", "Referrer-Policy":"no-referrer", "X-Frame-Options":"DENY"}

def failure(code, message, extra=None):
    return JSONResponse({"detail":message}, status_code=code, headers={**headers(), **(extra or {})})

def authorised(value, password):
    if not password: return False
    try:
        if not value.startswith("Basic "): return False
        raw=base64.b64decode(value[6:],validate=True).decode("utf-8")
        return hmac.compare_digest(raw.encode(),("pilot:"+password).encode())
    except (ValueError, UnicodeError):
        return False

def challenge():
    return failure(401,"Trusted tester access requires the shared password.",{"WWW-Authenticate":'Basic realm="TECREG pilot", charset="UTF-8"'})

@app.middleware("http")
async def operational_events(request:Request, call_next):
    path=request.url.path
    known=READ | POST | {"/availability","/pilot-login","/api/pilot/policy"}
    safe_path=path if path in known else "/other"
    start=time.monotonic()
    # Do not log availability polling as a unique visitor or set cross-site cookies.
    token=request.cookies.get(COOKIE,"")
    use_session=path in READ | POST | {"/pilot-login","/api/pilot/policy"}
    fresh=use_session and not re.fullmatch(r"[a-f0-9]{64}",token)
    if fresh: token=secrets.token_hex(32)
    session=hashlib.sha256(token.encode()).hexdigest() if use_session else ""
    tier="trusted" if authorised(request.headers.get("authorization",""),request.app.state.password) else "anonymous"
    request.state.session=session
    request.state.ip_key=""
    if use_session and request.app.state.trust_proxy_ip:
        peer=request.client.host if request.client else ""
        forwarded=request.headers.getlist("x-forwarded-for")
        if peer in {"127.0.0.1","::1"} and len(forwarded)==1:
            try:
                request.state.ip_key=request.app.state.telemetry.ip_key(forwarded[0].strip())
            except ValueError:
                pass
    request.state.tier=tier
    request.state.received_bytes=0
    recent=request.app.state.recent
    while recent and recent[0] < start-60: recent.popleft()
    if len(recent)>=300:
        # Keep high-volume rejected traffic from growing the database without bound.
        return failure(429,"Service traffic limit reached.",{"Retry-After":"60"})
    recent.append(start)
    try:
        response=await call_next(request)
    except Exception:
        response=failure(503,"Application temporarily unavailable.")
    if fresh:
        response.set_cookie(COOKIE,token,max_age=86400*30,httponly=True,secure=True,samesite="lax")
    try:
        request.app.state.telemetry.record(session,tier,safe_path,request.method,response.status_code,int((time.monotonic()-start)*1000),request.state.received_bytes,ip_key=request.state.ip_key)
    except Exception:
        # Fail closed for further expensive requests if storage becomes unavailable.
        return failure(503,"Pilot monitoring unavailable.")
    return response

@app.get("/availability")
async def availability(request:Request):
    origin=request.headers.get("origin","")
    h=headers()
    if origin in PUBLIC_ORIGINS: h["Access-Control-Allow-Origin"]=origin
    h["Vary"]="Origin"
    try:
        r=await request.app.state.client.get("/api/health",timeout=3)
        ready=r.status_code==200 and r.json().get("status")=="ready" and r.json().get("benchmark_enabled") is False
    except (httpx.HTTPError,ValueError):
        ready=False
    return JSONResponse({"status":("busy" if request.app.state.slot.locked() else "reachable") if ready else "unavailable"},headers=h,status_code=200 if ready else 503)

@app.get("/api/pilot/policy")
async def policy(request:Request):
    if request.app.state.mode=="restricted" and request.state.tier!="trusted":
        return challenge()
    return JSONResponse({"mode":request.app.state.mode,"tier":request.state.tier,
        "requests_per_24h":ASK_DAY,"assess_per_24h":ASSESS_DAY,"interval_seconds":0,
        "documents_per_24h":DOC_DAY,"documents_enabled":request.app.state.public_documents,
        "document_max_characters":PUBLIC_DOC_CHARS,"document_formats":[".txt",".md"],
        "global_requests_per_hour":None,"max_waiting":MAX_WAITING,"retry_seconds":RETRY_SECONDS,"ip_limits_enabled":request.app.state.trust_proxy_ip},headers=headers())

@app.get("/pilot-login")
async def login(request:Request):
    if request.app.state.mode=="open": return failure(404,"Trusted access is not configured.")
    if request.state.tier!="trusted": return challenge()
    return RedirectResponse("/workspace.html",status_code=303,headers=headers())

def check_documents(body):
    docs=body.get("documents")
    description=body.get("description","")
    if not isinstance(description,str) or not isinstance(docs,list) or len(docs)!=1:
        raise ValueError("Submit one short text or Markdown document.")
    d=docs[0]
    if not isinstance(d,dict) or not isinstance(d.get("name"),str) or not d["name"].lower().endswith((".txt",".md")):
        raise ValueError("Public document intake supports TXT and Markdown only.")
    raw=base64.b64decode(d["data"],validate=True).decode("utf-8-sig")
    if not raw.strip() or len(raw)+len(description)>PUBLIC_DOC_CHARS:
        raise ValueError("Public document plus description must be at most 5,000 characters.")
    if "\x00" in raw: raise ValueError("Invalid text document.")

@app.api_route("/{path:path}",methods=["GET","POST","HEAD","PUT","PATCH","DELETE","OPTIONS"])
async def proxy(path:str,request:Request):
    path="/"+path
    method=request.method
    if not ((method in {"GET","HEAD"} and path in READ) or (method=="POST" and path in POST)):
        return failure(404,"Not available in the pilot.")
    if request.app.state.mode=="restricted" and request.state.tier!="trusted": return challenge()
    if path=="/api/assess/sources" and not request.app.state.public_documents:
        return failure(403,"Public document intake is not enabled yet.")
    if request.url.query: return failure(400,"Query parameters are not supported.")
    data=b""
    charge=False
    if method=="POST":
        origin=request.headers.get("origin")
        if origin and origin not in request.app.state.public_origins | {"http://127.0.0.1:8780"}:
            return failure(403,"Cross-origin submission is not allowed.")
        if request.headers.get("content-type","").split(";")[0].strip().lower()!="application/json":
            return failure(415,"JSON required.")
        parts=[]
        size=0
        async for part in request.stream():
            size+=len(part)
            request.state.received_bytes=size
            if size>MAX_BODY: return failure(413,"Request too large.")
            parts.append(part)
        data=b"".join(parts)
        try:
            body=json.loads(data)
            if not isinstance(body,dict): raise ValueError()
        except (ValueError,UnicodeError):
            return failure(400,"Invalid JSON.")
        if path=="/api/ask" and "benchmark_selector" in body:
            return failure(403,"Benchmark overrides are private.")
        if path=="/api/assess/sources":
            try: check_documents(body)
            except (ValueError,TypeError,KeyError) as exc: return failure(422,"Invalid or oversized public text document.")
        if path=="/api/assess/report" and not isinstance(body.get("intake"),dict):
            return failure(422,"Assessment intake required.")
        charge=path in EXPENSIVE and not (path=="/api/assess/intake" and body.get("manual") is True)
    async def forward():
        try:
            r=await request.app.state.client.request("GET" if method=="HEAD" else method,path,content=data if method=="POST" else None,headers={"Content-Type":"application/json"} if method=="POST" else {})
            if r.status_code>=500: return failure(503,"Application temporarily unavailable. Try again later.")
            response_headers={**headers(),"Content-Type":r.headers.get("content-type","application/octet-stream")}
            if method=="HEAD":
                response_headers["Content-Length"]=str(len(r.content))
                return Response(b"",status_code=r.status_code,headers=response_headers)
            return Response(r.content,status_code=r.status_code,headers=response_headers)
        except httpx.HTTPError:
            return failure(503,"Application temporarily unavailable. Try again later.")
    if charge:
        if request.app.state.trust_proxy_ip and not request.state.ip_key:
            return failure(503,"Verified client address unavailable.")
        state=request.app.state
        # Single event loop. No await between checking capacity and admission.
        if state.admitted >= 1 + MAX_WAITING:
            return failure(429,f"The queue is full. Please try again in about {RETRY_SECONDS} seconds.",
                           {"Retry-After":str(RETRY_SECONDS)})
        state.admitted+=1
        try:
            async with state.slot:  # asyncio.Lock serves waiters in FIFO order.
                if await request.is_disconnected():
                    return failure(499,"Client disconnected.")
                try:
                    h=await request.app.state.client.get("/api/health",timeout=3)
                    if h.status_code!=200 or h.json().get("benchmark_enabled") is not False:
                        return failure(503,"Pilot unavailable.")
                except (httpx.HTTPError,ValueError):
                    return failure(503,"Pilot unavailable.")
                limit=request.app.state.telemetry.reserve(request.state.session,request.state.tier,path,ip_key=request.state.ip_key)
                if limit:
                    return failure(429,limit[0],{"Retry-After":str(limit[1])})
                return await forward()
        finally:
            state.admitted-=1
    return await forward()
