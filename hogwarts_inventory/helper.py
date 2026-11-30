from functools import wraps

from flask import request, jsonify, json

from hogwarts_inventory.models import User

import decimal


def token_required(our_flask_function):
    @wraps(our_flask_function)
    def decorated(*args, **kwargs):
        token = None

        if 'x-access-token' in request.headers:
            # accepts "Bearer <token>" or a bare token
            token = request.headers['x-access-token'].split(' ')[-1]
        if not token:
            return jsonify({'message': 'Token is Missing'}), 401

        current_user_token = User.query.filter_by(token = token).first()
        if not current_user_token:
            return jsonify({'message': 'Token is invalid'}), 401
        return our_flask_function(current_user_token, *args, **kwargs)
    return decorated


class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return str(obj)
        return super(JSONEncoder, self).default(obj)
