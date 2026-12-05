"""VULNERABLE API  (port 5000)  -  contains a BOLA / IDOR flaw.

Root cause: the endpoint checks that the caller is LOGGED IN, but never checks
that the order they ask for BELONGS to them.
"""
from flask import Flask, jsonify, request
from common import ORDERS, current_user_id, login

app = Flask(__name__)


@app.post("/login")
def do_login():
    body = request.get_json(silent=True) or {}
    token = login(body.get("username"), body.get("password"))
    if not token:
        return jsonify(error="bad credentials"), 401
    return jsonify(token=token)


@app.get("/orders/<int:order_id>")
def get_order(order_id):
    # Authentication only: is the caller logged in?
    if current_user_id(request) is None:
        return jsonify(error="login required"), 401

    order = ORDERS.get(order_id)
    if order is None:
        return jsonify(error="not found"), 404

    # BUG: no ownership check here. Any logged-in user gets any order.
    return jsonify(order)


@app.put("/orders/<int:order_id>")
def update_order(order_id):
    if current_user_id(request) is None:
        return jsonify(error="login required"), 401
    order = ORDERS.get(order_id)
    if order is None:
        return jsonify(error="not found"), 404

    # BUG: same flaw on a write operation (attacker can change victim's data).
    body = request.get_json(silent=True) or {}
    if "address" in body:
        order["address"] = body["address"]
    return jsonify(order)


if __name__ == "__main__":
    app.run(port=5000)
