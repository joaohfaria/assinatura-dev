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
    

def test_admin_cria_plano(cliente_admin, nome_plano_teste):
    resposta = cliente_admin.post("/api/admin/planos", json={
        "nome": nome_plano_teste,
        "descricao": "Teste",
        "preco_centavos": 1000
    })
    dados = resposta.get_json()

    assert resposta.status_code == 201
    assert dados["nome"] == nome_plano_teste
    assert dados["preco_centavos"] == 1000


def test_admin_plano_preco_invalido(cliente_admin, nome_plano_teste):
    resposta = cliente_admin.post("/api/admin/planos", json={
        "nome": nome_plano_teste,
        "descricao": "Teste",
        "preco_centavos": 0
    })

    assert resposta.status_code == 400


def test_admin_edita_plano_inexistente(cliente_admin):
    resposta = cliente_admin.put("/api/admin/planos/9999", json={
        "nome": "Nao existe",
        "descricao": "Teste",
        "preco_centavos": 1000
    })

    assert resposta.status_code == 404


def test_admin_desativa_plano_inexistente(cliente_admin):
    resposta = cliente_admin.post("/api/admin/planos/9999/desativar")

    assert resposta.status_code == 404


def test_plano_desativado_some_da_vitrine(cliente_admin, nome_plano_teste):
    criado = cliente_admin.post("/api/admin/planos", json={
        "nome": nome_plano_teste,
        "descricao": "Teste",
        "preco_centavos": 1000
    })
    plano_id = criado.get_json()["id"]

    cliente_admin.post(f"/api/admin/planos/{plano_id}/desativar")

    vitrine = cliente_admin.get("/api/planos").get_json()["planos"]
    nomes = [plano["nome"] for plano in vitrine]

    assert nome_plano_teste not in nomes
     