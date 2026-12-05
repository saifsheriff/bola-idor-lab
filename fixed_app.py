"""FIXED API  (port 5001)  -  same endpoints, BOLA/IDOR removed.

Fix: every time we load an object by ID, compare its owner with the
authenticated user. If it is not theirs, answer 404 (not 403) so an attacker
cannot even tell which IDs exist.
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


def get_owned_order(order_id, user_id):
    """Return the order only if it belongs to user_id, else None.

    One central helper = the check cannot be forgotten on a single endpoint.
    """
    order = ORDERS.get(order_id)
    if order is None or order["owner_id"] != user_id:
        return None
    return order


@app.get("/orders/<int:order_id>")
def get_order(order_id):
    user_id = current_user_id(request)
    if user_id is None:
        return jsonify(error="login required"), 401

    order = get_owned_order(order_id, user_id)   # <-- the fix
    if order is None:
        return jsonify(error="not found"), 404
    return jsonify(order)


@app.put("/orders/<int:order_id>")
def update_order(order_id):
    user_id = current_user_id(request)
    if user_id is None:
        return jsonify(error="login required"), 401

    order = get_owned_order(order_id, user_id)   # <-- the fix
    if order is None:
        return jsonify(error="not found"), 404

    body = request.get_json(silent=True) or {}
    if "address" in body:
        order["address"] = body["address"]
    return jsonify(order)


if __name__ == "__main__":
    app.run(port=5001)
