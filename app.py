import os

from flask import Flask, jsonify, request
from flask_limiter.errors import RateLimitExceeded

from extensions import limiter
from routes.produto_routes import produto_bp
from routes.usuario_routes import usuario_bp


app = Flask(__name__)
ambiente = os.getenv("APP_ENV", "development").strip().lower()
secret_key = os.getenv("SECRET_KEY")
cookie_seguro = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
armazenamento_limites = os.getenv("RATELIMIT_STORAGE_URI", "memory://")

if ambiente == "production":
    if not secret_key:
        raise RuntimeError("SECRET_KEY deve ser definida em produção.")
    if not cookie_seguro:
        raise RuntimeError("SESSION_COOKIE_SECURE deve ser 1 em produção.")
    if armazenamento_limites.lower().startswith("memory://"):
        raise RuntimeError("Configure um armazenamento compartilhado para o limitador.")

app.secret_key = secret_key or "dev-marketplace-secret"
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=cookie_seguro,
    RATELIMIT_STORAGE_URI=armazenamento_limites,
)
limiter.init_app(app)
app.register_blueprint(usuario_bp)
app.register_blueprint(produto_bp)


@app.after_request
def adicionar_cabecalhos_seguranca(resposta):
    resposta.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "img-src 'self' https: data:; "
        "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
    )
    resposta.headers.setdefault("X-Content-Type-Options", "nosniff")
    resposta.headers.setdefault("X-Frame-Options", "DENY")
    resposta.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return resposta


@app.errorhandler(RateLimitExceeded)
def limite_de_requisicoes_excedido(_erro):
    if request.path.startswith("/api/") or request.path in {
        "/produtos",
        "/usuarios",
        "/session",
    }:
        return jsonify({
            "erro": "Limite de requisições excedido. Tente novamente mais tarde."
        }), 429
    return "Limite de requisições excedido. Tente novamente mais tarde.", 429


@app.errorhandler(404)
def pagina_nao_encontrada(_erro):
    if (
        request.path.startswith(("/produtos", "/usuarios"))
        or request.path == "/session"
    ):
        return {"erro": "Recurso não encontrado."}, 404
    return {"erro": "Página não encontrada."}, 404


@app.errorhandler(405)
def metodo_nao_permitido(_erro):
    if (
        request.path in {"/produtos", "/usuarios", "/session"}
        or request.path.startswith("/produtos/")
    ):
        return {"erro": "Método não permitido."}, 405
    return "Método não permitido.", 405


@app.errorhandler(500)
def erro_interno(_erro):
    return {"erro": "Erro interno do servidor."}, 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )