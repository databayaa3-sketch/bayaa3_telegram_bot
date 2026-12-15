import os
import json
from http.server import BaseHTTPRequestHandler
import urllib.request

BOT_TOKEN = os.environ.get("9025862393:AAGDkrV01Hx-b3TJ7KuIy91yy6-oBSYsZaQ", "")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"


def send_welcome_message(chat_id: int) -> None:
    if not BOT_TOKEN:
        return
    payload = json.dumps({
        "chat_id": chat_id,
        "text": "أهلاً بك"
    }).encode("utf-8")

    req = urllib.request.Request(
        TELEGRAM_API,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        resp.read()


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length)

        try:
            update = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid JSON")
            return

        message = update.get("message") or update.get("edited_message") or {}
        chat = message.get("chat") or {}
        chat_id = chat.get("id")

        if chat_id is not None:
            try:
                send_welcome_message(chat_id)
            except Exception as exc:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(f"Error: {exc}".encode("utf-8"))
                return

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Telegram webhook endpoint is running.")