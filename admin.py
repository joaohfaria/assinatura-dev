import os
from werkzeug.security import generate_password_hash
from conexao import conectar


def criar_admin():
    email = os.getenv('ADMIN_EMAIL')
    senha = os.getenv('ADMIN_SENHA')

    if not email or not senha:
        raise RuntimeError("ADMIN_EMAIL ou ADMIN_SENHA nao definidos. Confira o .env.")

    senha_hash = generate_password_hash(senha)

    db = None
    try:
        db = conectar()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, papel) "
            "VALUES (%s, %s, %s, %s) "
            "ON CONFLICT (email) DO NOTHING",
            ("Administrador", email.strip().lower(), senha_hash, "admin")
        )

        db.commit()
    finally:
        if db:
            db.close()