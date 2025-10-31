"""Flask application factory for BharatQA."""
import os
import logging
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

from src.config import get_config
from src.models import db


def create_app(config_name=None):
    """Create and configure the Flask application."""
    
    # Create Flask app
    app = Flask(
        __name__,
        template_folder='../templates',
        static_folder='../static'
    )
    
    # Load configuration
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Configure logging
    logging.basicConfig(
        level=logging.DEBUG if app.config['DEBUG'] else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Setup proxy fix for deployment behind reverse proxy
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Initialize database
    db.init_app(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        logging.info("Database tables created successfully")
    
    # Ensure required directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['CACHE_DIR'], exist_ok=True)
    os.makedirs(os.path.dirname(app.config['CHROMA_DB_DIR']), exist_ok=True)
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    logging.info(f"BharatQA app created with config: {config_name or 'default'}")
    
    return app


def register_blueprints(app):
    """Register Flask blueprints."""
    from src.routes.documents import documents_api_bp, documents_web_bp
    from src.routes.qa import qa_bp
    from src.routes.analytics import analytics_bp
    
    app.register_blueprint(documents_api_bp)
    app.register_blueprint(documents_web_bp)
    app.register_blueprint(qa_bp)
    app.register_blueprint(analytics_bp)
    
    logging.info("Blueprints registered successfully")


def register_error_handlers(app):
    """Register error handlers."""
    
    @app.errorhandler(404)
    def not_found_error(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        try:
            db.session.rollback()
        except Exception:
            pass  # Ignore rollback errors
        return {'error': 'Internal server error'}, 500
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return {'error': 'File too large (max 16MB)'}, 413
