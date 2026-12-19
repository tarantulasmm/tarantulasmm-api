"""Runs each client against a local mock of the API v2 (no network, no API key)."""

import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))
from tarantulasmm import TarantulaSMM, TarantulaSMMError  # noqa: E402

received = []


def respond(p):
    if p.get("key") != "test-key":
        return {"error": "Invalid API key"}
    a = p.get("action")
    if a == "balance":
        return {"balance": "100.84292", "currency": "USD"}
    if a == "services":
        return [{"service": 1, "name": "Followers", "type": "Default", "category": "First Category",
                 "rate": "0.90", "min": "50", "max": "10000", "refill": True, "cancel": True}]
    if a == "add":
        return {"order": 23501}
    if a == "status" and "orders" in p:
        return {i: {"status": "Completed"} for i in p["orders"].split(",")}
    if a == "status":
        return {"charge": "0.27819", "start_count": "3572", "status": "Partial", "remains": "157", "currency": "USD"}
    if a == "refill":
        return {"refill": "1"}
    if a == "refill_status":
        return {"status": "Completed"}
    if a == "cancel":
        return [{"order": int(i), "cancel": 1} for i in p["orders"].split(",")]
    return {"error": "Incorrect request"}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        p = dict(urllib.parse.parse_qsl(self.rfile.read(n).decode()))
        received.append(p)
        result = respond(p)
        out = json.dumps(result).encode()
        # The live API answers a wrong key with HTTP 401 and a JSON error body.
        self.send_response(401 if result == {"error": "Invalid API key"} else 200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass


def main():
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/api/v2" % server.server_port

    # Python
    api = TarantulaSMM("test-key", api_url=url)
    assert api.balance()["currency"] == "USD"
    assert api.services()[0]["service"] == 1
    assert api.add_order(1, "https://example.com/p", 100, runs=5, interval=60)["order"] == 23501
    last = received[-1]
    assert last["runs"] == "5" and last["interval"] == "60" and last["quantity"] == "100", last
    api.add_order(2, "https://example.com/p", comments="a\nb")
    assert "quantity" not in received[-1] and received[-1]["comments"] == "a\nb", received[-1]
    assert api.status(23501)["status"] == "Partial"
    assert set(api.multi_status([1, 2])) == {"1", "2"}
    assert received[-1]["orders"] == "1,2"
    assert api.refill(1)["refill"] == "1"
    assert api.refill_status(1)["status"] == "Completed"
    assert api.cancel([9, 2])[1]["cancel"] == 1
    try:
        TarantulaSMM("wrong", api_url=url).balance()
        raise AssertionError("expected error")
    except TarantulaSMMError as e:
        assert str(e) == "Invalid API key"
    print("python: ok")

    checks = {
        "php": ["php", "-r",
                "require '%s/php/TarantulaSMM.php';"
                "$a=new TarantulaSMM('test-key','%s');"
                "if($a->balance()['currency']!=='USD')exit(1);"
                "if($a->addOrder(1,'https://example.com/p',100,['runs'=>5])['order']!==23501)exit(1);"
                "if($a->multiStatus([1,2])['1']['status']!=='Completed')exit(1);"
                "try{(new TarantulaSMM('wrong','%s'))->balance();exit(1);}catch(TarantulaSMMException $e){if($e->getMessage()!=='Invalid API key')exit(1);}"
                "echo 'php: ok';" % (ROOT, url, url)],
        "node": ["node", "-e",
                 "const {TarantulaSMM,TarantulaSMMError}=require('%s/node/tarantulasmm');"
                 "(async()=>{const a=new TarantulaSMM('test-key',{apiUrl:'%s'});"
                 "if((await a.balance()).currency!=='USD')process.exit(1);"
                 "if((await a.addOrder(1,'https://example.com/p',100,{runs:5})).order!==23501)process.exit(1);"
                 "if((await a.multiStatus([1,2]))['1'].status!=='Completed')process.exit(1);"
                 "try{await new TarantulaSMM('wrong',{apiUrl:'%s'}).balance();process.exit(1);}"
                 "catch(e){if(!(e instanceof TarantulaSMMError)||e.message!=='Invalid API key')process.exit(1);}"
                 "console.log('node: ok');})();" % (ROOT, url, url)],
    }
    for name, cmd in checks.items():
        if not shutil.which(cmd[0]):
            print("%s: skipped (not installed)" % name)
            continue
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        print(r.stdout.strip() or r.stderr.strip())
        if r.returncode != 0:
            sys.exit("%s: FAILED" % name)
    server.shutdown()


if __name__ == "__main__":
    main()
