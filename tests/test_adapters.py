import importlib.util
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ai_feelings import EmotionalEngine
from ai_feelings.api import server


class RestTests(unittest.TestCase):
    def setUp(self):
        self.engine = EmotionalEngine()
        self.token = secrets.token_urlsafe()
        self.http = server(self.engine, self.token, 0, True)
        self.url = f"http://127.0.0.1:{self.http.server_port}"
        threading.Thread(
            target=self.http.serve_forever, args=(0.02,), daemon=True
        ).start()

    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.engine.close()

    def call(self, route, method="GET", data=None):
        r = Request(
            self.url + "/v1/" + route,
            data=json.dumps(data).encode() if data is not None else None,
            method=method,
            headers={"Authorization": "Bearer " + self.token},
        )
        with urlopen(r, timeout=5) as response:
            return json.load(response)

    def test_endpoints(self):
        self.assertEqual(self.call("health"), {"status": "ok"})
        self.call("personality", "PUT", {"personality": "professional"})
        self.assertEqual(self.call("personality")["name"], "professional")
        r = self.call(
            "interactions", "POST", {"audio": {"classification": {"kind": "joy"}}}
        )
        self.assertIn("joy", r["emotions"])
        self.assertEqual(self.call("state")["mood"], self.call("mood")["mood"])
        self.assertEqual(self.call("voice-guidance")["style"], "professional")
        self.assertEqual(len(self.call("export")["history"]), 1)
        self.call("memory", "DELETE")
        self.assertEqual(self.call("state")["emotions"], {})
        self.call("reset", "POST")
        self.assertEqual(self.call("export"), {})
        for route in ("/", "/app.js", "/style.css"):
            with urlopen(self.url + route) as response:
                self.assertGreater(len(response.read()), 500)

    def test_request_limits(self):
        with self.assertRaises(ValueError):
            server(self.engine, "weak")
        with self.assertRaises(HTTPError) as cm:
            urlopen(self.url + "/v1/export")
        self.assertEqual(cm.exception.code, 401)
        for body, code in [
            ({"user_id": "other"}, 400),
            ({"audio": []}, 400),
            ({"event": {"kind": "joy", "intensity": 2}}, 400),
            (["x"], 400),
            ({"message": "x" * 34000}, 413),
        ]:
            with self.assertRaises(HTTPError) as cm:
                self.call("interactions", "POST", body)
            self.assertEqual(cm.exception.code, code)
        with self.assertRaises(HTTPError) as cm:
            self.call("unknown")
        self.assertEqual(cm.exception.code, 404)
        self.engine.close()
        with (
            self.assertLogs("ai_feelings.api", "ERROR"),
            self.assertRaises(HTTPError) as cm,
        ):
            self.call("state")
        self.assertEqual(cm.exception.code, 503)

    @unittest.skipUnless(shutil.which("node"), "Node 18+ needed")
    def test_js(self):
        path = Path(__file__).resolve().parents[1] / "integrations/typescript/test.mjs"
        subprocess.run(
            ["node", str(path)],
            env={**os.environ, "BASE": self.url, "TOKEN": self.token},
            check=True,
            timeout=20,
        )


@unittest.skipUnless(importlib.util.find_spec("mcp"), "MCP extra needed")
class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        params = StdioServerParameters(
            command=sys.executable, args=["-m", "ai_feelings.mcp_server"]
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as client,
        ):
            await client.initialize()
            self.assertEqual(len((await client.list_tools()).tools), 9)
            for name, params, expected in [
                ("set_personality", {"personality": "caring"}, "caring"),
                ("process_interaction", {"message": "thanks"}, "gratitude"),
                ("get_current_mood", {}, "uplifted"),
                ("get_response_guidance", {}, "kindness"),
                ("get_voice_guidance", {}, "warm"),
                ("export_user_data", {}, "history"),
                ("forget_memories", {}, "Cleared"),
                ("reset_emotional_state", {}, "Reset"),
                ("get_emotional_state", {}, "steady"),
            ]:
                result = await client.call_tool(name, params)
                self.assertFalse(result.isError)
                self.assertIn(expected, str(result.content))
