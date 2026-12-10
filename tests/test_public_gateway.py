import base64
import os
import sys
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import public_gateway as gw

PASSWORD="test-password-for-pilot-only"
AUTH={"Authorization":"Basic "+base64.b64encode(("pilot:"+PASSWORD).encode()).decode()}

class FakeUpstream:
    def __init__(self,ready=True): self.ready=ready
    async def get(self,path,**kwargs):
        return httpx.Response(200,json={"status":"ready","benchmark_enabled":False,"llm_url":"private"}) if self.ready else httpx.Response(503)
    async def request(self,method,path,**kwargs):
        if method=="HEAD": return httpx.Response(405)
        return httpx.Response(200,json={"path":path})

class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"TECREG_PILOT_PASSWORD":PASSWORD,"TECREG_ACCESS_MODE":"hybrid","TECREG_PILOT_DB":str(Path(self.tmp.name)/"pilot.sqlite3"),"TECREG_PUBLIC_DOCUMENTS":"1","TECREG_TRUST_PROXY_IP":"0"})
        self.env.start()
        self.client=TestClient(gw.app,base_url="https://app.tecreg.eu")
        self.client.__enter__()
        self.real=gw.app.state.client
        gw.app.state.client=FakeUpstream()
    def tearDown(self):
        gw.app.state.client=self.real
        self.client.__exit__(None,None,None)
        self.env.stop()
        self.tmp.cleanup()
    def test_public_status(self):
        r=self.client.get("/availability",headers={"Origin":"https://tecreg.eu"})
        self.assertEqual(r.json(),{"status":"reachable"})
        self.assertEqual(r.headers["access-control-allow-origin"],"https://tecreg.eu")
    def test_offline(self):
        gw.app.state.client=FakeUpstream(False)
        self.assertEqual(self.client.get("/availability").status_code,503)
    def test_authentication(self):
        self.assertEqual(self.client.get("/assess.html").status_code,200)
        self.assertEqual(self.client.get("/pilot-login").status_code,401)
        self.assertEqual(self.client.get("/api/pilot/policy").json()["tier"],"anonymous")
        self.assertEqual(self.client.get("/api/pilot/policy",headers=AUTH).json()["tier"],"trusted")
        self.assertEqual(self.client.get("/assess.html",headers=AUTH).status_code,200)
    def test_private_paths(self):
        for path in ["/api/health","/docs","/openapi.json","/.env.tecreg"]:
            self.assertEqual(self.client.get(path,headers=AUTH).status_code,404)
        self.assertEqual(self.client.post("/api/assess/sources",headers=AUTH,json={}).status_code,422)
    def test_no_benchmark(self):
        self.assertEqual(self.client.post("/api/ask",headers=AUTH,json={"question":"test","benchmark_selector":"llm"}).status_code,403)
    def test_json_and_limits(self):
        self.assertEqual(self.client.post("/api/ask",headers=AUTH,content="x").status_code,415)
        self.assertEqual(self.client.post("/api/ask",headers=AUTH,json={"question":"x"*gw.MAX_BODY}).status_code,413)
    def test_forward(self):
        self.assertEqual(self.client.post("/api/ask",headers=AUTH,json={"question":"test"}).json(),{"path":"/api/ask"})
    def test_cross_origin(self):
        self.assertEqual(self.client.post("/api/ask",headers={**AUTH,"Origin":"https://other.invalid"},json={"question":"test"}).status_code,403)
    def test_busy(self):
        self.client.portal.call(gw.app.state.slot.acquire)
        try:
            self.assertEqual(self.client.post("/api/ask",headers=AUTH,json={"question":"test"}).status_code,429)
        finally:
            self.client.portal.call(gw.app.state.slot.release)

    def test_trial_cooldown(self):
        self.client.get("/assess.html")
        self.assertEqual(self.client.post("/api/ask",json={"question":"test"}).status_code,200)
        r=self.client.post("/api/ask",json={"question":"test"})
        self.assertEqual(r.status_code,429)
        self.assertIn("Retry-After",r.headers)
    def test_cheap_requests_do_not_consume_quota(self):
        self.client.get("/assess.html")
        for _ in range(6):
            self.assertEqual(self.client.post("/api/assess/route",json={}).status_code,200)
        self.assertEqual(self.client.post("/api/ask",json={"question":"test"}).status_code,200)
    def test_document(self):
        self.client.get("/assess.html")
        doc={"documents":[{"name":"case.md","data":base64.b64encode(b"Test project").decode()}]}
        self.assertEqual(self.client.post("/api/assess/sources",json=doc).status_code,200)
        self.assertEqual(self.client.post("/api/assess/sources",json=doc).status_code,429)
    def test_document_formats(self):
        doc={"documents":[{"name":"test.pdf","data":"YWJj"}]}
        self.assertEqual(self.client.post("/api/assess/sources",json=doc).status_code,422)
    def test_document_switch(self):
        gw.app.state.public_documents=False
        self.assertEqual(self.client.post("/api/assess/sources",json={}).status_code,403)
    def test_restricted_mode(self):
        gw.app.state.mode="restricted"
        self.assertEqual(self.client.get("/assess.html").status_code,401)
        self.assertEqual(self.client.get("/assess.html",headers=AUTH).status_code,200)
    def test_persistent_daily_and_document_limits(self):
        from pilot_telemetry import Telemetry
        t=gw.app.state.telemetry
        now=1000000
        self.assertIsNone(t.reserve("a","anonymous","/api/assess/sources",now))
        self.assertIsNotNone(t.reserve("a","anonymous","/api/assess/sources",now+121))
        for i in range(1,5):
            self.assertIsNone(t.reserve("a","anonymous","/api/ask",now+i*121))
        t=Telemetry(t.path)
        self.assertIsNotNone(t.reserve("a","anonymous","/api/ask",now+605))
        self.assertIsNone(t.reserve("a","anonymous","/api/ask",now+86401))
    def test_global_limit(self):
        t=gw.app.state.telemetry
        for i in range(30):
            self.assertIsNone(t.reserve(str(i),"anonymous","/api/ask",1000000))
        self.assertIsNotNone(t.reserve("new","anonymous","/api/ask",1000001))
    def test_telemetry_no_content(self):
        self.client.get("/assess.html")
        self.client.post("/api/ask",json={"question":"unique-private-test-string"})
        report=gw.app.state.telemetry.report()
        self.assertEqual(report["requests"],2)
        self.assertEqual(report["observed_sessions"],1)
        self.assertNotIn(b"unique-private-test-string",gw.app.state.telemetry.path.read_bytes())

    def test_ip_limit_across_sessions(self):
        t=gw.app.state.telemetry
        key=t.ip_key("192.0.2.1")
        self.assertIsNone(t.reserve("a","anonymous","/api/ask",1000000,ip_key=key))
        self.assertIsNotNone(t.reserve("b","anonymous","/api/ask",1000001,ip_key=key))
        self.assertIsNone(t.reserve("b","anonymous","/api/ask",1000121,ip_key=key))
        self.assertIsNone(t.reserve("c","anonymous","/api/ask",1000121,ip_key=t.ip_key("192.0.2.2")))
        self.assertEqual(t.ip_key("2001:db8::1"),t.ip_key("2001:db8::2"))
        from pilot_telemetry import Telemetry
        self.assertEqual(Telemetry(t.path).ip_key("192.0.2.1"),key)
    def test_missing_verified_ip_fails_closed(self):
        gw.app.state.trust_proxy_ip=True
        self.assertEqual(self.client.post("/api/ask",json={"question":"test"}).status_code,503)
    def test_untrusted_peer_header_not_accepted(self):
        gw.app.state.trust_proxy_ip=True
        self.assertEqual(self.client.post("/api/ask",headers={"X-Forwarded-For":"192.0.2.1"},json={"question":"test"}).status_code,503)

    def test_head_read_only(self):
        for path in ["/assess.html","/workspace.html","/style.css","/api/assess/schema"]:
            r=self.client.head(path)
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.content,b"")
            self.assertGreater(int(r.headers["content-length"]),0)
        self.assertEqual(self.client.head("/api/health").status_code,404)
        self.assertEqual(self.client.head("/api/ask").status_code,404)
