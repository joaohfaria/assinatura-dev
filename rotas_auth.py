from flask import Blueprint, request, session as sessao
from werkzeug.security import generate_password_hash, check_password_hash
from conexao import conectar
from seguranca import exigir_login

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

@auth_bp.route('/api/login', methods=['POST'])
def login():
    dados = request.get_json(silent=True) or {}
    
    email = dados.get("email")
    senha = dados.get("senha")
    
    if not all([email, senha]):
        return{"erro": "Preencha e-mail e senha."}, 400
    
    email = email.strip().lower()
    
    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        
        cursor.execute("SELECT id, nome, senha_hash, papel FROM usuarios WHERE email = %s ", (email,))
        
        encontrado = cursor.fetchone()
        #encontrado[0] = id, [1] = nome, [2] = senha_hash, [3] = papel
        
        if not encontrado or not check_password_hash(encontrado[2], senha):
            return{"erro": "E-mail ou senha inválidos."}, 401
        
        
    finally:
        if db:
            db.close()
            
    sessao.clear()
    sessao['usuario_id'] = encontrado[0]
    sessao['papel'] = encontrado[3]

    return {"id": encontrado[0], "nome": encontrado[1], "papel": encontrado[3]}, 200
    
@auth_bp.route('/api/logout', methods=['POST'])
def logout():
    sessao.clear()
    return {"mensagem": "Até logo"}, 200

@auth_bp.route('/api/me', methods=['GET'])
def me():
    erro = exigir_login()
    
    if erro:
        return erro
    
    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        
        cursor.execute("SELECT id, nome, email, papel FROM usuarios WHERE id = %s", (sessao['usuario_id'],))
    
        usuario = cursor.fetchone()
        
        if not usuario:
            sessao.clear()
            return{"erro": "Por favor, efetue login."}, 401

    finally:
        if db:
            db.close()  
            
    return {"id": usuario[0], "nome": usuario[1], "email": usuario[2], "papel": usuario[3]}, 200     
        
    
    


    
    