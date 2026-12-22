"""Application de démonstration : page web + API + base de données."""
from flask import Flask, jsonify, render_template, request

from app import db

HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
    "Cache-Control": "no-store",
}


def create_app():
    app = Flask(__name__)
    db.init()

    @app.after_request
    def secure_headers(response):
        response.headers.update(HEADERS)
        return response

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    def search(term):
        return db.query("SELECT name, price FROM products WHERE lower(name) LIKE ? ORDER BY name",
                        (f"%{term.lower()[:50]}%",))

    @app.get("/")
    def index():
        term = request.args.get("q", "")
        return render_template("index.html", q=term, products=search(term))

    @app.get("/api/products")
    def products():
        return jsonify([{"name": n, "price": p} for n, p in search(request.args.get("q", ""))])

    return app
