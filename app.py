import os

from flask import Flask

from routes.produto_routes import produto_bp
from routes.usuario_routes import usuario_bp


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-marketplace-secret")
app.register_blueprint(usuario_bp)
app.register_blueprint(produto_bp)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )