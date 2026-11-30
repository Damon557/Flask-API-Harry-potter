from flask import Blueprint, request, jsonify
from hogwarts_inventory.helper import token_required
from hogwarts_inventory.models import db, Wand, wand_schema, wands_schema

api = Blueprint('api', __name__, url_prefix = '/api')

WAND_FIELDS = ('name', 'description', 'price', 'spell_strenght', 'casting_time', 'casting_speed', 'dimensions', 'weight', 'cost_of_production', 'series')


def read_wand_json():
    data = request.get_json(silent = True)
    data = data if isinstance(data, dict) else {}
    return data, [f for f in WAND_FIELDS if f not in data]


def missing_response(missing):
    return jsonify({'message': 'Missing fields', 'missing': missing}), 400


def owned_wand(current_user_token, id):
    return Wand.query.filter_by(id = id, user_token = current_user_token.token).first_or_404()


@api.route('/hogwarts', methods = ['POST'])
@token_required
def create_hogwarts(current_user_token):
    data, missing = read_wand_json()
    if missing:
        return missing_response(missing)

    wand = Wand(**{f: data[f] for f in WAND_FIELDS}, user_token = current_user_token.token)
    db.session.add(wand)
    db.session.commit()
    return jsonify(wand_schema.dump(wand))


@api.route('/wands/<id>', methods = ['GET'])
@token_required
def get_wand(current_user_token, id):
    return jsonify(wand_schema.dump(owned_wand(current_user_token, id)))


@api.route('/wands', methods = ['GET'])
@token_required
def get_wands(current_user_token):
    wands = Wand.query.filter_by(user_token = current_user_token.token).all()
    return jsonify(wands_schema.dump(wands))


@api.route('/wands/<id>', methods = ['POST', 'PUT'])
@token_required
def update_wand(current_user_token, id):
    wand = owned_wand(current_user_token, id)
    data, missing = read_wand_json()
    if missing:
        return missing_response(missing)

    for f in WAND_FIELDS:
        setattr(wand, f, data[f])
    db.session.commit()
    return jsonify(wand_schema.dump(wand))


@api.route('/wands/<id>', methods = ["DELETE"])
@token_required
def delete_wand(current_user_token, id):
    wand = owned_wand(current_user_token, id)
    db.session.delete(wand)
    db.session.commit()
    return jsonify(wand_schema.dump(wand))
