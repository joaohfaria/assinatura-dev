from flask import Flask
import os
from dotenv import load_dotenv
from rotas_saude import saude_bp

load_dotenv()
FLASK_DEBUG = os.getenv('FLASK_DEBUG') == '1'

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

if not app.secret_key:
    raise RuntimeError("SECRET_KEY nao definido. Por favor, defina a variável de ambiente SECRET_KEY.")

app.register_blueprint(saude_bp)

if __name__ == '__main__':
    app.run(debug=FLASK_DEBUG, host='0.0.0.0')