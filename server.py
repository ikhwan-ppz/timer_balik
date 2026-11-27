"""Serve the countdown timer on this PC.

Set the time to count down to in TARGET_TIME below (24-hour HH:MM),
or pass it when starting:  python server.py 17:30

Run:  python server.py        (or double-click start-timer.bat)
Open: http://localhost:8080   on this PC
      http://<this-PC-IP>:8080 from other devices on the same network
"""
import http.server
import json
import os
import re
import socket
import socketserver
import sys
import webbrowser

# ---- Set your countdown time here (24-hour format) ----
TARGET_TIME = "18:00"
# --------------------------------------------------------

HOST = "0.0.0.0"  # listen on all network interfaces (this PC and other devices)
PORT = 8081
os.chdir(os.path.dirname(os.path.abspath(__file__)))

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if args:
    TARGET_TIME = args[0]

m = re.fullmatch(r"(\d{1,2}):(\d{2})", TARGET_TIME.strip())
if not m or int(m[1]) > 23 or int(m[2]) > 59:
    sys.exit(f'"{TARGET_TIME}" is not a valid time. Use 24-hour HH:MM, for example 17:30.')
TARGET_TIME = f"{int(m[1]):02d}:{m[2]}"


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
    }

    def do_GET(self):
        if self.path.split("?")[0] == "/config.json":
            body = json.dumps({"target": TARGET_TIME}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def log_message(self, *args):
        pass  # keep the console quiet (the page checks config.json every 30s)


def local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


socketserver.ThreadingTCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer((HOST, PORT), Handler) as httpd:
    print(f"Counting down to {TARGET_TIME}")
    print(f"Listening on {HOST}:{PORT}")
    print(f"This PC: http://localhost:{PORT}")
    print(f"Other devices on your network: http://{local_ip()}:{PORT}")
    print("Press Ctrl+C to stop.")
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://localhost:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
