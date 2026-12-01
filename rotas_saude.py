from flask import Blueprint, jsonify
from conexao import conectar

saude_bp = Blueprint('saude', __name__)

@saude_bp.route('/api/saude', methods=["GET"])
def saude():
    db = None
    
    try:
        db = conectar()
        cursor = db.cursor()
        
        cursor.execute("SELECT 1")
        
    finally:
        if db:
            db.close()
    
    return jsonify({"status": "ok", "banco": "ok"})

