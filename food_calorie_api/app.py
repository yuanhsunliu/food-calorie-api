"""Flask application for Food Calorie API."""

import os
from flask import Flask, send_file
from flask_restful import Api
from flask_swagger_ui import get_swaggerui_blueprint
from flask_cors import CORS

from .resources import FoodListResource, FoodStatsResource


def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)
    
    # Enable CORS for all routes
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    api = Api(app)
    
    # Register API resources
    api.add_resource(FoodListResource, '/api/foods')
    api.add_resource(FoodStatsResource, '/api/foods/stats')
    
    # Swagger UI configuration
    SWAGGER_URL = '/api/docs'
    API_URL = '/openapi.yaml'
    
    swaggerui_blueprint = get_swaggerui_blueprint(
        SWAGGER_URL,
        API_URL,
        config={
            'app_name': "Food Calorie API",
            'docExpansion': 'list',
            'defaultModelsExpandDepth': 3
        }
    )
    
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)
    
    # Serve OpenAPI spec from project root
    @app.route('/openapi.yaml')
    def openapi_spec():
        openapi_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'openapi.yaml')
        return send_file(openapi_path, mimetype='text/yaml')
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5001)
