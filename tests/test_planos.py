# ---------- Planos ----------

def test_lista_publica_de_planos(client):
    resposta = client.get("/api/planos")
    dados = resposta.get_json()

    assert resposta.status_code == 200
    assert len(dados["planos"]) >= 3
 
    
def test_criar_plano_sem_login(client):
    resposta = client.post("/api/admin/planos", json={
        "nome": "PYTEST Plano",
        "descricao": "Teste",
        "preco_centavos": 1000
    })

    assert resposta.status_code == 401


def test_aluno_nao_cria_plano(client, aluno_teste):
    client.post("/api/login", json={
        "email": aluno_teste["email"],
        "senha": aluno_teste["senha"]
    })

    resposta = client.post("/api/admin/planos", json={
        "nome": "PYTEST Plano",
        "descricao": "Teste",
        "preco_centavos": 1000
    })

    assert resposta.status_code == 403 
    

def test_admin_lista_todos_planos(cliente_admin):
    resposta = cliente_admin.get("/api/admin/planos")
     
    assert resposta.status_code == 200
     