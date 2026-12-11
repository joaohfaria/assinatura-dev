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

        cursor.execute("""CREATE TABLE IF NOT EXISTS planos(
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            nome TEXT NOT NULL UNIQUE,
            descricao TEXT NOT NULL,
            preco_centavos INTEGER NOT NULL CHECK (preco_centavos > 0),
            ativo BOOLEAN NOT NULL DEFAULT TRUE,
            stripe_price_id TEXT 
            )""")
        
        #cursor.execute(
            #"INSERT INTO planos (nome, descricao, preco_centavos) VALUES (%s, %s, %s) ON CONFLICT (nome) DO NOTHING"
            #)
        
        db.commit()
    
    finally:
        if db:
            db.close()
    
    print("Banco pronto.")

