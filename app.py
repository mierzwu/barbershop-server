from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from routes import barbers_bp, services_bp, reservations_bp, public_bp, availability_bp
from routes.auth import auth_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)
    JWTManager(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(availability_bp)
    app.register_blueprint(barbers_bp)
    app.register_blueprint(services_bp)
    app.register_blueprint(reservations_bp)

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Nie znaleziono zasobu"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Metoda niedozwolona"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return jsonify({"error": "Błąd serwera"}), 500

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
