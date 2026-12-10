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
    
