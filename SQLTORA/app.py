from flask import Flask, send_from_directory
from flask_cors import CORS
from backend.config import Config
from backend.api.routes import api_bp

def create_app():
    app = Flask(__name__, static_folder='frontend', static_url_path='/')
    app.config.from_object(Config)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    app.register_blueprint(api_bp, url_prefix='/api')
    
    @app.route('/')
    def index():
        return send_from_directory('frontend', 'index.html')
    
    @app.route('/<path:path>')
    def static_files(path):
        return send_from_directory('frontend', path)
    
    return app

app = create_app()

if __name__ == '__main__':
    print("SQLtoRA v2 Running → http://localhost:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)