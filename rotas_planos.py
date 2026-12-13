from flask import Blueprint
from conexao import conectar

planos_bp = Blueprint('planos', __name__)


@planos_bp.route('/api/planos', methods=['GET'])
def listar_planos():
    db = None
    try:
        db = conectar()
        cursor = db.cursor()

        cursor.execute(
            "SELECT id, nome, descricao, preco_centavos FROM planos WHERE ativo ORDER BY preco_centavos"
        )
        linhas = cursor.fetchall()
        # cada linha: [0] = id, [1] = nome, [2] = descricao, [3] = preco_centavos

        lista = []
        for linha in linhas:
            lista.append({
                "id": linha[0],
                "nome": linha[1],
                "descricao": linha[2],
                "preco_centavos": linha[3]
            })
    finally:
        if db:
            db.close()

    return {"planos": lista}, 200