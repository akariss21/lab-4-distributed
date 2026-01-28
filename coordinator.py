
import argparse, http.server, socketserver, json, threading, time, urllib.request

STATE = {}
PARTICIPANTS = []

def send(p, path, data):
    req = urllib.request.Request(p + path, data=json.dumps(data).encode(), headers={'Content-Type':'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=5).read().decode())

def two_phase_commit(txid, key, value):
    votes = []
    for p in PARTICIPANTS:
        try:
            r = send(p, "/prepare", {"txid":txid, "key":key, "value":value})
            votes.append(r["vote"])
        except:
            votes.append("NO")
    decision = "COMMIT" if all(v=="YES" for v in votes) else "ABORT"
    for p in PARTICIPANTS:
        try:
            send(p, "/decision", {"txid":txid, "decision":decision})
        except: pass
    return decision

class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        l = int(self.headers['Content-Length'])
        data = json.loads(self.rfile.read(l).decode())
        if self.path == "/start":
            txid = data["txid"]
            key, value = data["key"], data["value"]
            res = two_phase_commit(txid, key, value)
            self.send_response(200); self.end_headers()
            self.wfile.write(json.dumps({"result":res}).encode())

def run(port, participants):
    global PARTICIPANTS
    PARTICIPANTS = participants
    with socketserver.TCPServer(("", port), Handler) as httpd:
        print("Coordinator on", port)
        httpd.serve_forever()

if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--participants", nargs="+", required=True)
    args = ap.parse_args()
    run(args.port, args.participants)
