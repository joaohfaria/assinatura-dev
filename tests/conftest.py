import pytest
from werkzeug.security import generate_password_hash

from main import app
from conexao import conectar

# Dados de teste: nunca use o e-mail ou a senha do admin aqui
ALUNO_EMAIL = "pytest_aluno@teste.local"
ALUNO_SENHA = "senha_de_teste_123"
CADASTRO_EMAIL = "pytest_cadastro@teste.local"


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def apagar_usuario(email):
    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        cursor.execute("DELETE FROM usuarios WHERE email = %s", (email,))
        db.commit()
    finally:
        if db:
            db.close()


@pytest.fixture
def aluno_teste():
    # Limpa antes, caso um teste anterior tenha quebrado no meio
    apagar_usuario(ALUNO_EMAIL)

    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash) VALUES (%s, %s, %s)",
            ("Aluno Pytest", ALUNO_EMAIL, generate_password_hash(ALUNO_SENHA))
        )
        db.commit()
    finally:
        if db:
            db.close()

    yield {"nome": "Aluno Pytest", "email": ALUNO_EMAIL, "senha": ALUNO_SENHA}

    # Limpa depois do teste
    apagar_usuario(ALUNO_EMAIL)


@pytest.fixture
def email_cadastro():
    apagar_usuario(CADASTRO_EMAIL)
    yield CADASTRO_EMAIL
    apagar_usuario(CADASTRO_EMAIL)
    

ADMIN_TESTE_EMAIL = "pytest_admin@teste.local"
ADMIN_TESTE_SENHA = "senha_admin_teste_123"


@pytest.fixture
def admin_teste():
    apagar_usuario(ADMIN_TESTE_EMAIL)

    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, papel) VALUES (%s, %s, %s, %s)",
            ("Admin Pytest", ADMIN_TESTE_EMAIL, generate_password_hash(ADMIN_TESTE_SENHA), "admin")
        )
        db.commit()
    finally:
        if db:
            db.close()

    yield {"email": ADMIN_TESTE_EMAIL, "senha": ADMIN_TESTE_SENHA}

    apagar_usuario(ADMIN_TESTE_EMAIL)


@pytest.fixture
def cliente_admin(client, admin_teste):
    client.post("/api/login", json={
        "email": admin_teste["email"],
        "senha": admin_teste["senha"]
    })
    return client


PLANO_TESTE_NOME = "PYTEST Plano"


def apagar_plano(nome):
    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        cursor.execute("DELETE FROM planos WHERE nome = %s", (nome,))
        db.commit()
    finally:
        if db:
            db.close()


@pytest.fixture
def nome_plano_teste():
    apagar_plano(PLANO_TESTE_NOME)
    yield PLANO_TESTE_NOME
    apagar_plano(PLANO_TESTE_NOME)
    
