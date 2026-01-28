
import argparse, http.server, socketserver, json, os

STORE = {}
WAL = ""

def log(line):
    with open(WAL,"a") as f:
        f.write(line+"\n")
        f.flush()
        os.fsync(f.fileno())

class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        l = int(self.headers['Content-Length'])
        data = json.loads(self.rfile.read(l).decode())
        if self.path == "/prepare":
            log(f"PREPARE {data['txid']} {data['key']} {data['value']}")
            self.send_response(200); self.end_headers()
            self.wfile.write(json.dumps({"vote":"YES"}).encode())
        elif self.path == "/decision":
            if data["decision"]=="COMMIT":
                STORE[data["txid"]] = (data["decision"])
                log(f"COMMIT {data['txid']}")
            else:
                log(f"ABORT {data['txid']}")
            self.send_response(200); self.end_headers()
            self.wfile.write(b"OK")

def run(pid, port, wal):
    global WAL
    WAL = wal
    with socketserver.TCPServer(("", port), Handler) as httpd:
        print(f"Participant {pid} on {port}")
        httpd.serve_forever()

if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--id")
    ap.add_argument("--port", type=int)
    ap.add_argument("--wal")
    args = ap.parse_args()
    run(args.id, args.port, args.wal)
