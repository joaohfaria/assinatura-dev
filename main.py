from flask import Flask
import os
from dotenv import load_dotenv
from rotas_saude import saude_bp
from database import criar_tabelas
from admin import criar_admin
from rotas_auth import auth_bp
from rotas_planos import planos_bp
from rotas_admin import admin_bp

load_dotenv()
FLASK_DEBUG = os.getenv('FLASK_DEBUG') == '1'

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

if not app.secret_key:
    raise RuntimeError("SECRET_KEY nao definido. Por favor, defina a variável de ambiente SECRET_KEY.")

criar_tabelas()
criar_admin()

app.register_blueprint(saude_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(planos_bp)
app.register_blueprint(admin_bp)

@app.errorhandler(404)
def nao_encontrado(erro):
    return {"erro": "Rota não encontrada."}, 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return {"erro": "Método não permitido nesta rota."}, 405

if __name__ == '__main__':
    app.run(debug=FLASK_DEBUG, host='0.0.0.0')