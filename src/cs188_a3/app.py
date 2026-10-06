import os.path
from functools import wraps

from flask import Flask, g, jsonify, request
from flask_bcrypt import Bcrypt
from flask_restful import Api, Resource, reqparse
from flask_talisman import Talisman

def init_api(app: Flask) -> None:
    api = Api(app)
    api.add_resource(Hello, '/')

def create_app() -> Flask:
    """Create and configure the Flask app."""
    app = Flask(__name__)
    app.config["PREFERRED_URL_SCHEME"] = "http"
    Talisman(app, force_https=True)
    init_api(app)
    @app.teardown_appcontext # closes connections to database when returning from a resource
    def close_db(exception):
        db = g.pop('db', None)
        if db is not None:
            db.conn.close()
    return app

def run_app(debug: bool = True) -> None:
    create_app().run(debug=debug)

class Hello(Resource):
# Get is a special method for a resource.
    def get(self):
        return jsonify({"message": "Hello World!"})