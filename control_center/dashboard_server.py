import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

ALERTS = []
HTML_PATH = os.path.join(os.path.dirname(__file__), "index.html")


class ORCADashboardHandler(BaseHTTPRequestHandler):
    def _send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            with open(HTML_PATH, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == "/api/alerts":
            self._send_json({"alerts": ALERTS})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/api/alert":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8")
            alert = json.loads(raw)
            alert["received_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            alert["dispatch_status"] = "108 AMBULANCE & POLICE NOTIFIED"
            ALERTS.insert(0, alert)
            print(f"[108 DISPATCH] Alert logged for {alert.get('vehicle_id')} -> {alert.get('offline_address')}")
            self._send_json({"status": "dispatched", "alert": alert}, 201)
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8080), ORCADashboardHandler)
    print("ORCA 108 Emergency Control Center running at http://127.0.0.1:8080")
    server.serve_forever()
