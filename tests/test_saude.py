def test_saude_responde_ok(client):
    resposta = client.get("/api/saude")

    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados is not None
    assert dados["status"] == "ok"
    assert dados["banco"] == "ok"