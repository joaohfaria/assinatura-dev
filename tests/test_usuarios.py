# ---------- Cadastro ----------

def test_cadastro_sucesso(client, email_cadastro):
    resposta = client.post("/api/cadastro", json={
        "nome": "Novo Aluno",
        "email": email_cadastro,
        "senha": "12345678"
    })
    dados = resposta.get_json()

    assert resposta.status_code == 201
    assert dados["email"] == email_cadastro
    assert "id" in dados
    assert "senha_hash" not in dados


def test_cadastro_email_padronizado(client, email_cadastro):
    resposta = client.post("/api/cadastro", json={
        "nome": "Novo Aluno",
        "email": "  " + email_cadastro.upper() + "  ",
        "senha": "12345678"
    })

    assert resposta.status_code == 201
    assert resposta.get_json()["email"] == email_cadastro


def test_cadastro_email_repetido(client, aluno_teste):
    resposta = client.post("/api/cadastro", json={
        "nome": "Outro Nome",
        "email": aluno_teste["email"],
        "senha": "12345678"
    })

    assert resposta.status_code == 409


def test_cadastro_senha_curta(client, email_cadastro):
    resposta = client.post("/api/cadastro", json={
        "nome": "Novo Aluno",
        "email": email_cadastro,
        "senha": "123"
    })

    assert resposta.status_code == 400


def test_cadastro_sem_corpo(client):
    resposta = client.post("/api/cadastro")

    assert resposta.status_code == 400


# ---------- Login ----------

def test_login_certo(client, aluno_teste):
    resposta = client.post("/api/login", json={
        "email": aluno_teste["email"],
        "senha": aluno_teste["senha"]
    })
    dados = resposta.get_json()

    assert resposta.status_code == 200
    assert dados["papel"] == "aluno"
    assert "senha_hash" not in dados


def test_login_senha_errada(client, aluno_teste):
    resposta = client.post("/api/login", json={
        "email": aluno_teste["email"],
        "senha": "senha_errada_123"
    })

    assert resposta.status_code == 401


def test_login_mesma_mensagem_para_email_e_senha(client, aluno_teste):
    senha_errada = client.post("/api/login", json={
        "email": aluno_teste["email"],
        "senha": "senha_errada_123"
    })
    email_inexistente = client.post("/api/login", json={
        "email": "ninguem_pytest@teste.local",
        "senha": "senha_errada_123"
    })

    assert senha_errada.get_json()["erro"] == email_inexistente.get_json()["erro"]


# ---------- Quem está logado ----------

def test_me_sem_login(client):
    resposta = client.get("/api/me")

    assert resposta.status_code == 401


def test_me_com_login(client, aluno_teste):
    client.post("/api/login", json={
        "email": aluno_teste["email"],
        "senha": aluno_teste["senha"]
    })
    resposta = client.get("/api/me")
    dados = resposta.get_json()

    assert resposta.status_code == 200
    assert dados["email"] == aluno_teste["email"]


def test_logout_encerra_sessao(client, aluno_teste):
    client.post("/api/login", json={
        "email": aluno_teste["email"],
        "senha": aluno_teste["senha"]
    })
    client.post("/api/logout")
    resposta = client.get("/api/me")

    assert resposta.status_code == 401