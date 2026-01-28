
import argparse, json, urllib.request

def start(coord, txid, key, value):
    req = urllib.request.Request(coord+"/start", data=json.dumps({
        "txid":txid, "key":key, "value":value
    }).encode(), headers={'Content-Type':'application/json'})
    print(urllib.request.urlopen(req).read().decode())

if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--coord")
    ap.add_argument("--txid")
    ap.add_argument("--key")
    ap.add_argument("--value")
    args = ap.parse_args()
    start(args.coord, args.txid, args.key, args.value)
