"""Automated before/after check. Starts both apps, runs assertions.

Run:  python test_lab.py
"""
import subprocess
import sys
import time
import requests

procs = [
    subprocess.Popen([sys.executable, "vulnerable_app.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
    subprocess.Popen([sys.executable, "fixed_app.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
]
time.sleep(2)

def alice_headers(base):
    t = requests.post(f"{base}/login", json={"username": "alice", "password": "alice123"}).json()["token"]
    return {"Authorization": f"Bearer {t}"}

try:
    vuln, fixed = "http://127.0.0.1:5000", "http://127.0.0.1:5001"

    # --- Vulnerable: alice CAN read bob's order 3 and change it ---
    h = alice_headers(vuln)
    assert requests.get(f"{vuln}/orders/3", headers=h).status_code == 200, "vuln: read should work"
    assert requests.put(f"{vuln}/orders/3", headers=h, json={"address": "X"}).status_code == 200, "vuln: write should work"
    print("PASS  vulnerable app: alice reads/modifies bob's order (BOLA confirmed)")

    # --- Fixed: alice CANNOT touch bob's order, but CAN use her own ---
    h = alice_headers(fixed)
    assert requests.get(f"{fixed}/orders/3", headers=h).status_code == 404, "fixed: read must be blocked"
    assert requests.put(f"{fixed}/orders/3", headers=h, json={"address": "X"}).status_code == 404, "fixed: write must be blocked"
    assert requests.get(f"{fixed}/orders/1", headers=h).status_code == 200, "fixed: own order must work"
    assert requests.get(f"{fixed}/orders/1").status_code == 401, "fixed: no token must be 401"
    print("PASS  fixed app: other users' orders blocked, own order still works")
finally:
    for p in procs:
        p.terminate()
