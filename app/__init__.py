"""Flask application factory for Futuryn AI."""

from flask import Flask, jsonify

from app.db import DatabaseManager
from app.routes.assessment_routes import assessment_bp
from app.routes.auth_routes import auth_bp
from app.routes.main_routes import main_bp
from app.security import get_csrf_token
from config import Config


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Shared database helper attached to app instance
    app.db = DatabaseManager(config_class.db_config())

    # Inject CSRF token helper into all Jinja2 templates
    @app.context_processor
    def inject_security_helpers():
        return {"csrf_token": get_csrf_token}

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(assessment_bp)

    @app.get("/health")
    def health_check():
        """Smoke-test endpoint verifying Flask and MySQL connectivity."""
        try:
            db_ok = app.db.ping()
            return jsonify(
                {
                    "app": "Futuryn AI",
                    "phase": 3,
                    "status": "ok" if db_ok else "degraded",
                    "database": "connected" if db_ok else "unreachable",
                }
            ), (200 if db_ok else 503)
        except Exception as exc:
            return jsonify(
                {
                    "app": "Futuryn AI",
                    "phase": 3,
                    "status": "error",
                    "database": "disconnected",
                    "detail": str(exc),
                }
            ), 503

    return app
