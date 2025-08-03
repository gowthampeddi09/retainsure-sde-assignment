from flask import Flask, jsonify
from . import db
from . import routes

def create_app(test_config=None):
    # Create and configure the app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev', # Should be overridden in production
        DATABASE='users.db',
    )

    if test_config is None:
        # Load the instance config, if it exists, when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # Load the test config if passed in
        app.config.from_mapping(test_config)

    # Initialize the database
    db.init_app(app)

    # Register the blueprint for routes
    app.register_blueprint(routes.bp)

    # Health check endpoint
    @app.route('/')
    def home():
        return "User Management System: Healthy"

    return app