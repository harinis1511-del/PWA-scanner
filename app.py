"""
LastMile Scanner PWA - Backend
Entry point for Flask application
"""

from flask import Flask, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from app.models import db

# Load environment variables
load_dotenv()

def create_app():
    """Application factory"""
    app = Flask(__name__)
    
    # Configuration
    app.config['DEBUG'] = os.getenv('DEBUG', 'True').lower() == 'true'
    app.config['JSON_SORT_KEYS'] = False
    
    # Database Configuration
    db_path = os.getenv('DATABASE_URL', 'sqlite:///lastmile_scanner.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = db_path
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize Database
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    # CORS Setup
    cors_origins = os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(',')
    CORS(app, resources={r"/api/*": {"origins": cors_origins}})
    
    # ============ Register Blueprints ============
    from app.routes.integrations import register_integration_routes
    register_integration_routes(app)
    
    # ============ Health Check Routes ============
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """API health check"""
        return jsonify({
            'status': 'healthy',
            'service': 'LastMile Scanner Backend',
            'version': '1.0.0'
        }), 200
    
    @app.route('/', methods=['GET'])
    def home():
        """Home route"""
        return jsonify({
            'message': 'LastMile Scanner PWA - Backend API',
            'status': 'running',
            'endpoints': {
                'health': '/api/health',
                'otp_sms': '/api/otp/sms/*',
                'otp_whatsapp': '/api/otp/whatsapp/*',
                'payments': '/api/payment/*',
                'delivery': '/api/delivery/*'
            }
        }), 200
    
    # ============ Error Handlers ============
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.getenv('API_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

