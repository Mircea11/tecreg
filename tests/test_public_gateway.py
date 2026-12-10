import base64
import os
import sys
import unittest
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
        return httpx.Response(200,json={"path":path})

class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{"TECREG_PILOT_PASSWORD":PASSWORD})
        self.env.start()
        self.client=TestClient(gw.app)
        self.client.__enter__()
        self.real=gw.app.state.client
        gw.app.state.client=FakeUpstream()
    def tearDown(self):
        gw.app.state.client=self.real
        self.client.__exit__(None,None,None)
        self.env.stop()
    def test_public_status(self):
        r=self.client.get("/availability",headers={"Origin":"https://tecreg.eu"})
        self.assertEqual(r.json(),{"status":"reachable"})
        self.assertEqual(r.headers["access-control-allow-origin"],"https://tecreg.eu")
    def test_offline(self):
        gw.app.state.client=FakeUpstream(False)
        self.assertEqual(self.client.get("/availability").status_code,503)
    def test_authentication(self):
        self.assertEqual(self.client.get("/assess.html").status_code,401)
        self.assertEqual(self.client.get("/assess.html",headers=AUTH).status_code,200)
    def test_private_paths(self):
        for path in ["/api/health","/docs","/openapi.json","/.env.tecreg"]:
            self.assertEqual(self.client.get(path,headers=AUTH).status_code,404)
        self.assertEqual(self.client.post("/api/assess/sources",headers=AUTH,json={}).status_code,404)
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
