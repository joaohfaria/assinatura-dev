from flask import Blueprint, request
from conexao import conectar
from seguranca import exigir_admin
from validacoes import validar_plano

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/api/admin/planos', methods=['POST'])
def criar_plano():
    erro = exigir_admin()
        
    if erro:
        return erro
    
    dados = request.get_json(silent=True) or {}
    
    nome = dados.get("nome")
    descricao = dados.get("descricao")
    preco_centavos = dados.get("preco_centavos")
    
    if not all([nome, descricao]):
        return {"erro": "Preencha nome, descricao e preço."}, 400
    
    if not isinstance(preco_centavos, int) or preco_centavos <= 0:
        return {"erro": "O preço precisa ser um número inteiro maior que zero, em centavos."}, 400
    
    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        
        cursor.execute(
            "SELECT id FROM planos WHERE nome = %s ", (nome,))
        if cursor.fetchone():
            return {"erro": "Já existe um plano com esse nome."}, 409
        
        cursor.execute("INSERT INTO planos (nome, descricao, preco_centavos) VALUES (%s, %s, %s) RETURNING id",
                    (nome, descricao, preco_centavos))
        
        novo_id = cursor.fetchone()[0]
        
        db.commit()
        
    finally:
        if db:
            db.close()
            
    return {"id": novo_id, "nome": nome, "descricao": descricao, "preco_centavos": preco_centavos }, 201
                       
@admin_bp.route('/api/admin/planos/<int:plano_id>/desativar', methods=['POST'])
def desativar_plano(plano_id):
    erro = exigir_admin()

    if erro:
        return erro

    db = None
    try:
        db = conectar()
        cursor = db.cursor()

        cursor.execute("UPDATE planos SET ativo = FALSE WHERE id = %s", (plano_id,))

        if cursor.rowcount == 0:
            return {"erro": "Plano não encontrado."}, 404

        db.commit()
    finally:
        if db:
            db.close()

    return {"mensagem": "Plano desativado."}, 200    

@admin_bp.route('/api/admin/planos/<int:plano_id>', methods=['PUT'])
def editar_plano(plano_id):
    erro = exigir_admin()

    if erro:
        return erro

    dados = request.get_json(silent=True) or {}

    nome = dados.get("nome")
    descricao = dados.get("descricao")
    preco_centavos = dados.get("preco_centavos")

    erro_validacao = validar_plano(dados)
    if erro_validacao:
        return {"erro": erro_validacao}, 400

    db = None
    try:
        db = conectar()
        cursor = db.cursor()

        cursor.execute("SELECT id FROM planos WHERE nome = %s AND id != %s", (nome, plano_id))
        if cursor.fetchone():
            return {"erro": "Já existe outro plano com esse nome."}, 409

        cursor.execute(
            "UPDATE planos SET nome = %s, descricao = %s, preco_centavos = %s WHERE id = %s",
            (nome, descricao, preco_centavos, plano_id)
        )
        if cursor.rowcount == 0:
            return {"erro": "Plano não encontrado."}, 404

        db.commit()
    finally:
        if db:
            db.close()

    return {"id": plano_id, "nome": nome, "descricao": descricao, "preco_centavos": preco_centavos}, 200    

@admin_bp.route('/api/admin/planos', methods=['GET'])
def listar_todos_planos():
    erro = exigir_admin()

    if erro:
        return erro

    db = None
    try:
        db = conectar()
        cursor = db.cursor()

        cursor.execute(
            "SELECT id, nome, descricao, preco_centavos, ativo FROM planos ORDER BY preco_centavos"
        )
        linhas = cursor.fetchall()
        # cada linha: [0] id, [1] nome, [2] descricao, [3] preco_centavos, [4] ativo

        lista = []
        for linha in linhas:
            lista.append({
                "id": linha[0],
                "nome": linha[1],
                "descricao": linha[2],
                "preco_centavos": linha[3],
                "ativo": linha[4]
            })
    finally:
        if db:
            db.close()

    return {"planos": lista}, 200