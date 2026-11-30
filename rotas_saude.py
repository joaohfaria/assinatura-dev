from flask import Blueprint, jsonify

saude_bp = Blueprint('saude', __name__)

@saude_bp.route('/api/saude', methods=["GET"])
def saude():
    return jsonify({"status": "ok"}), 200

