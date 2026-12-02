import pytest
from main import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
        
def test_saude_responde_ok(client):
    resposta = client.get("/api/saude")

    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados is not None
    
