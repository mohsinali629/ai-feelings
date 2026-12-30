"""Single-principal loopback HTTP adapter with an optional static demo."""

import hmac
import json
import logging
import os
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .adapters import OWNER, interact, local_engine
from .engine import EmotionalEngine
from .memory import StorageError
from .model import Data

log = logging.getLogger(__name__)
STATIC = {"/": "index.html", "/style.css": "style.css", "/app.js": "app.js"}


class UnknownRoute(LookupError):
    pass


def dispatch(engine: EmotionalEngine, method: str, path: str, data: Data) -> Data:
    if type(data) is not dict:
        raise ValueError("object required")
    user = OWNER
    if method == "POST" and path == "/v1/interactions":
        return interact(engine, data)
    if method == "PUT" and path == "/v1/personality" and set(data) == {"personality"}:
        return engine.set_personality(user, data["personality"])
    if data:
        raise ValueError("unexpected body")
    if method == "DELETE" and path == "/v1/memory":
        engine.forget_memories(user)
    elif method == "POST" and path == "/v1/reset":
        engine.reset(user)
    elif method == "GET":
        if path == "/v1/health":
            return {"status": "ok"}
        if path == "/v1/personality":
            return engine.get_personality(user)
        if path == "/v1/export":
            return engine.export_user_data(user)
        if path not in ("/v1/state", "/v1/mood", "/v1/voice-guidance"):
            raise UnknownRoute
        result = engine.get_state(user)
        if path == "/v1/state":
            return result.to_dict()
        if path == "/v1/mood":
            return {"mood": result.mood}
        if path == "/v1/voice-guidance":
            return result.voice_guidance
        raise UnknownRoute
    else:
        raise UnknownRoute
    return {"ok": True}


def server(
    engine: EmotionalEngine, token: str, port: int = 8765, web: bool = False
) -> ThreadingHTTPServer:
    if not token.isascii() or not token.isprintable() or len(token.strip()) < 24:
        raise ValueError(
            "set AI_FEELINGS_TOKEN to a random ASCII token of at least 24 characters"
        )

    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, format: str, *args: object) -> None:
            pass

        def reply(
            self, status: int, data: Data | bytes, mime: str = "application/json"
        ) -> None:
            body = (
                data
                if isinstance(data, bytes)
                else json.dumps(data, allow_nan=False).encode()
            )
            self.send_response(status)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def handle_request(self) -> None:
            if web and self.command == "GET" and self.path in STATIC:
                name = STATIC[self.path]
                mime = {
                    "html": "text/html",
                    "css": "text/css",
                    "js": "text/javascript",
                }[name.split(".")[-1]]
                return self.reply(
                    200, (Path(__file__).with_name("web") / name).read_bytes(), mime
                )
            auth = self.headers.get("Authorization", "")
            if not auth.isascii() or not hmac.compare_digest(auth, "Bearer " + token):
                return self.reply(401, {"error": "unauthorized"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 <= size <= 32768 or "Transfer-Encoding" in self.headers:
                    return self.reply(413, {"error": "body limit"})
                body = json.loads(self.rfile.read(size).decode()) if size else {}
                result = dispatch(engine, self.command, self.path, body)
            except StorageError:
                return self.reply(503, {"error": "incompatible storage"})
            except (ValueError, TypeError, RecursionError):
                return self.reply(400, {"error": "invalid request"})
            except UnknownRoute:
                return self.reply(404, {"error": "unknown endpoint"})
            except (sqlite3.Error, OverflowError):
                log.error("storage_failure", extra={"operation": "request"})
                return self.reply(503, {"error": "storage unavailable"})
            self.reply(200, result)

        do_GET = do_POST = do_DELETE = do_PUT = handle_request

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def run(web: bool) -> None:
    token = secrets.token_urlsafe(32) if web else os.getenv("AI_FEELINGS_TOKEN", "")
    with (
        local_engine(demo=web) as engine,
        server(engine, token, int(os.getenv("AI_FEELINGS_PORT", "8765")), web) as http,
    ):
        url = f"http://127.0.0.1:{http.server_port}/"
        print(url + ("#" + token if web else ""), flush=True)
        http.serve_forever()


def main() -> None:
    run(False)


def demo() -> None:
    run(True)
