from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import threading
import time
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
WEB_APP_URL = "https://symphonious-snickerdoodle-fe8e48.netlify.app/"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"DamaArenaBot is alive")

    def log_message(self, format, *args):
        return


def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


def tg_request(method, data=None):
    url = f"{API_URL}/{method}"
    if data is not None:
        encoded = urllib.parse.urlencode(data).encode("utf-8")
        req = urllib.request.Request(url, data=encoded)
    else:
        req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_start_message(chat_id, first_name):
    name = first_name or "ተጫዋች"
    text = (
        f"ሰላም {name}! ወደ Dama Arena እንኳን በደህና መጡ።\n\n"
        "ጨዋታውን ለመጀመር ከታች ያለውን አዝራር ይንኩ።"
    )
    reply_markup = {
        "inline_keyboard": [
            [
                {
                    "text": "ዳማ አሬና ክፈት (Play Dama)",
                    "web_app": {"url": WEB_APP_URL},
                }
            ]
        ]
    }
    tg_request(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text,
            "reply_markup": json.dumps(reply_markup, ensure_ascii=False),
        },
    )


def run_bot():
    if not BOT_TOKEN:
        print("ስህተት: BOT_TOKEN አልተዋቀረም!")
        return
    print("DamaArenaBot በ Render ላይ እየሠራ ነው...")
    offset = None
    while True:
        try:
            params = {"timeout": 25}
            if offset is not None:
                params["offset"] = offset
            res = tg_request("getUpdates", params)
            for item in res.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message") or {}
                txt = (msg.get("text") or "").strip()
                chat = msg.get("chat") or {}
                user = msg.get("from") or {}
                if txt.startswith("/start") and chat.get("id"):
                    send_start_message(chat["id"], user.get("first_name"))
        except Exception as e:
            print("ስህተት አጋጥሟል፣ እንደገና ይሞክራል:", e)
            time.sleep(3)


if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    run_bot()
