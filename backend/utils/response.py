from flask import jsonify


def ok(data=None, msg="success"):
    return jsonify({"code": 200, "msg": msg, "data": data})


def fail(msg="error", code=400, data=None):
    return jsonify({"code": code, "msg": msg, "data": data})
