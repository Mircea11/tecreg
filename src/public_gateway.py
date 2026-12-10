"""Single-worker pilot gateway. Bind only to loopback; terminate TLS at tunnel."""
import asyncio
import base64
import hmac
import json
import os
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import Response, JSONResponse

UPSTREAM = "http://127.0.0.1:8002"
MAX_BODY = 1_000_000
PUBLIC_ORIGINS = {"https://tecreg.eu", "https://www.tecreg.eu"}
PAGES = {"/", "/workspace.html", "/assess.html", "/style.css", "/assets/hero-europe-night.jpg"}
READ = PAGES | {"/api/assess/schema"}
POST = {"/api/ask", "/api/assess/intake", "/api/assess/route", "/api/assess/report"}
# Document uploads are deliberately excluded pending confidentiality and resource tests.

@asynccontextmanager
async def lifespan(app):
    password = os.environ.get("TECREG_PILOT_PASSWORD", "")
    if len(password) < 16:
        raise RuntimeError("Set TECREG_PILOT_PASSWORD (at least 16 characters).")
    app.state.password = password
    app.state.slot = asyncio.Lock()
    async with httpx.AsyncClient(base_url=UPSTREAM, timeout=httpx.Timeout(180,connect=3), trust_env=False) as client:
        app.state.client = client
        yield

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)

def headers():
    return {"Cache-Control":"no-store", "X-Content-Type-Options":"nosniff", "Referrer-Policy":"no-referrer", "X-Frame-Options":"DENY"}

def failure(code, message, extra=None):
    return JSONResponse({"detail":message}, status_code=code, headers={**headers(), **(extra or {})})

def authorised(value, password):
    try:
        if not value.startswith("Basic "): return False
        raw=base64.b64decode(value[6:],validate=True).decode("utf-8")
        return hmac.compare_digest(raw.encode(),("pilot:"+password).encode())
    except (ValueError, UnicodeError):
        return False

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
    return JSONResponse({"status":"reachable" if ready else "unavailable"},headers=h,status_code=200 if ready else 503)

@app.api_route("/{path:path}",methods=["GET","POST","HEAD","PUT","PATCH","DELETE","OPTIONS"])
async def proxy(path:str,request:Request):
    path="/"+path
    method=request.method
    if not ((method in {"GET","HEAD"} and path in READ) or (method=="POST" and path in POST)):
        return failure(404,"Not available in the pilot.")
    if not authorised(request.headers.get("authorization",""),request.app.state.password):
        return failure(401,"Pilot access required.",{"WWW-Authenticate":'Basic realm="TECREG pilot", charset="UTF-8"'})
    # Do not proxy query overrides, cookies, client-supplied forwarding or authorization headers.
    if request.url.query: return failure(400,"Query parameters are not supported.")
    data=b""
    if method=="POST":
        origin=request.headers.get("origin")
        expected="https://"+request.headers.get("host","")
        if origin and origin not in {expected,"https://app.tecreg.eu","http://127.0.0.1:8780"}:
            return failure(403,"Cross-origin submission is not allowed.")
        if request.headers.get("content-type","").split(";")[0].strip().lower()!="application/json":
            return failure(415,"JSON required.")
        async for part in request.stream():
            data+=part
            if len(data)>MAX_BODY: return failure(413,"Request too large.")
        try:
            body=json.loads(data)
            if not isinstance(body,dict): raise ValueError()
        except (ValueError,UnicodeError):
            return failure(400,"Invalid JSON.")
        if path=="/api/ask" and "benchmark_selector" in body:
            return failure(403,"Benchmark overrides are private.")
        if path=="/api/assess/report":
            intake=body.get("intake")
            if not isinstance(intake,dict) or any(k.startswith("source_") for k in intake):
                return failure(403,"Document-based reports are private during the pilot.")
    async def forward():
        try:
            r=await request.app.state.client.request(method,path,content=data if method=="POST" else None,headers={"Content-Type":"application/json"} if method=="POST" else {})
            if r.status_code>=500: return failure(503,"Application temporarily unavailable. Try again later.")
            return Response(r.content,status_code=r.status_code,headers={**headers(),"Content-Type":r.headers.get("content-type","application/octet-stream")})
        except httpx.HTTPError:
            return failure(503,"Application temporarily unavailable. Try again later.")
    if method=="POST":
        if request.app.state.slot.locked():
            return failure(429,"The application is busy. Please retry shortly.",{"Retry-After":"15"})
        async with request.app.state.slot:
            # Do not offer benchmark-enabled backend to the public pilot.
            try:
                h=await request.app.state.client.get("/api/health",timeout=3)
                if h.status_code!=200 or h.json().get("benchmark_enabled") is not False:
                    return failure(503,"Pilot unavailable.")
            except (httpx.HTTPError,ValueError):
                return failure(503,"Pilot unavailable.")
            return await forward()
    return await forward()
