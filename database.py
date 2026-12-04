from conexao import conectar

def criar_tabelas():
    db = None
    try:
        db = conectar()
        cursor = db.cursor()
        
    
        cursor.execute("""CREATE TABLE IF NOT EXISTS usuarios(
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            papel TEXT NOT NULL DEFAULT 'aluno' CHECK (papel IN('aluno', 'admin')),
            criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
            )""")
    
        db.commit()
    
    finally:
        if db:
            db.close()
    
    print("Banco pronto.")
