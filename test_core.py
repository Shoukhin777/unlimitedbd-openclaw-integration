# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_degraded(self):
        self.assertEqual(run(E)["overall"],"not_ready")
    def test_ready(self):
        self.assertEqual(run(dict(E,readyz=200))["overall"],"ready")
    def test_down(self):
        self.assertEqual(run(dict(E,healthz=0))["overall"],"not_live")
    def test_startup(self):
        self.assertEqual(run(dict(E,startupz=503))["overall"],"starting_or_unverified")
    def test_auth(self):
        self.assertEqual(run(dict(E,readyz=401))["overall"],"authorization_required")
    def test_real_http(self):
        import threading
        from http.server import HTTPServer,BaseHTTPRequestHandler
        from core import live
        class H(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_GET(self):self.send_response(503 if self.path=="/readyz" else 200);self.end_headers()
        s=HTTPServer(("127.0.0.1",0),H);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:self.assertEqual(live(E,"http://127.0.0.1:"+str(s.server_port))["overall"],"not_ready")
        finally:s.shutdown();s.server_close();t.join(5)
