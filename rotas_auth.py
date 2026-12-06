from flask import Blueprint, request
from werkzeug.security import generate_password_hash
from conexao import conectar

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/api/cadastro', methods=['POST'])
def cadastro():
    dados = request.get_json(silent=True) or {}

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")

    if not all([nome, email, senha]):
        return {"erro": "Preencha nome, e-mail e senha."}, 400

    if "@" not in email:
        return {"erro": "E-mail inválido."}, 400

    if len(senha) < 8:
        return {"erro": "A senha precisa ter pelo menos 8 caracteres."}, 400

    email = email.strip().lower()

    db = None
    try:
        db = conectar()
        cursor = db.cursor()

        cursor.execute("SELECT id FROM usuarios WHERE email = %s", (email,))
        if cursor.fetchone():
            return {"erro": "Este e-mail já está cadastrado."}, 409

        senha_hash = generate_password_hash(senha)
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash) VALUES (%s, %s, %s) RETURNING id",
            (nome, email, senha_hash)
        )
        novo_id = cursor.fetchone()[0]

        db.commit()
    finally:
        if db:
            db.close()

    return {"id": novo_id, "nome": nome, "email": email}, 201