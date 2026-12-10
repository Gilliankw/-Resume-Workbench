import base64
import json
from pathlib import Path
import shutil
from threading import Thread
import unittest
import urllib.error
import urllib.request

from app import Handler, ThreadingHTTPServer

ROOT=Path(__file__).resolve().parents[1]

class TestHttp(unittest.TestCase):
    def setUp(self):
        self.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        self.thread=Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.base=f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self,path,data=None,headers=None):
        opts={} if headers is None else headers.copy()
        if data is not None: opts["Content-Type"]="application/json"
        req=urllib.request.Request(self.base+path,data=None if data is None else json.dumps(data).encode(),headers=opts)
        return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=50)

    def test_pipeline_through_http(self):
        for path in ("/","/app.js","/style.css"):
            with self.request(path) as f: self.assertEqual(f.status,200)
        content=(ROOT/"examples/demo-resume.txt").read_bytes()
        with self.request("/api/extract",{"name":"demo.txt","file":base64.b64encode(content).decode()}) as f:
            blocks=json.load(f)["blocks"]
        report=json.loads((ROOT/"examples/demo-analysis.json").read_text())
        with self.request("/api/report",{"ids":[x["id"] for x in blocks],"report":report}) as f:
            self.assertEqual(75,sum(x["points"] for x in json.load(f)["scores"].values()))
        for b in blocks: b["status"]="reference"
        blocks[2],blocks[3]=blocks[3],blocks[2]
        with self.request("/api/export",{"blocks":blocks,"mode":"flow","format":"docx"}) as f:
            self.assertEqual(f.read(2),b"PK")
        if shutil.which("soffice"):
            with self.request("/api/export",{"blocks":blocks,"mode":"flow","format":"pdf"}) as f:
                self.assertEqual(f.headers["X-Pages"],"1")
                self.assertEqual(f.read(4),b"%PDF")

    def test_foreign_origin_is_denied(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.request("/api/extract",{},{"Origin":"https://example.com"})
        self.assertEqual(ctx.exception.code,403)
