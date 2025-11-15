from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

# Import extensions
from extensions import db, migrate

def create_app():
    # Load environment variables
    load_dotenv()
    
    # Initialize Flask app
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://postgres:password@localhost:5432/visitor_logs')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    
    # Import models to ensure they are registered with SQLAlchemy
    from models import Visitor, Appointment, VisitorLog, Department
    
    # Import and register routes
    from routes import visitor_bp, appointment_bp, report_bp
    app.register_blueprint(visitor_bp, url_prefix='/api/visitors')
    app.register_blueprint(appointment_bp, url_prefix='/api/appointments')
    app.register_blueprint(report_bp, url_prefix='/api/reports')
    
    return app

# Create app instance
app = create_app()

@app.route('/')
def home():
    return jsonify({
        'message': 'Visitor Logs API',
        'version': '1.0.0',
        'endpoints': {
            'visitors': '/api/visitors',
            'appointments': '/api/appointments',
            'reports': '/api/reports'
        }
    })

@app.route('/health')
def health_check():
    try:
        # Test database connection
        from sqlalchemy import text
        db.session.execute(text('SELECT 1'))
        return jsonify({'status': 'healthy', 'database': 'connected'})
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
