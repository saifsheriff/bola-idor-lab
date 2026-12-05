# API BOLA / IDOR Lab (CCY4104 - Web Security)

A small local lab showing **Broken Object Level Authorization (BOLA / IDOR)**,
the #1 risk in the OWASP API Security Top 10.

> Local use only. Never run the exploit against a system you do not own.

## Files
| File | Purpose |
|---|---|
| `common.py` | Fake users, orders, token login (shared) |
| `vulnerable_app.py` | API with the BOLA flaw (port 5000) |
| `fixed_app.py` | Same API with the ownership check added (port 5001) |
| `exploit.py` | Attack script (logs in as alice, reads/modifies bob's orders) |
| `test_lab.py` | Automated before/after check |

## Setup
```bash
pip install flask requests
```

## Run the demo (3 terminals)
```bash
python vulnerable_app.py          # terminal 1  -> :5000
python fixed_app.py               # terminal 2  -> :5001
python exploit.py http://127.0.0.1:5000   # terminal 3: attack WORKS
python exploit.py http://127.0.0.1:5001   # terminal 3: attack BLOCKED
```

## Quick automated check
```bash
python test_lab.py
```

## How it works
- Alice (user 1) owns orders 1-2. Bob (user 2) owns orders 3-4.
- Vulnerable: `GET/PUT /orders/<id>` only checks the caller is logged in, so alice can read and edit bob's orders by changing the ID.
- Fixed: the order is loaded through `get_owned_order(order_id, user_id)`, which returns nothing unless `owner_id` matches the caller. Not-yours answers `404`, so IDs cannot be probed.
