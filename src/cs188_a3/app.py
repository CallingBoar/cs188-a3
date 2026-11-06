import os.path
from functools import wraps

from flask import Flask, g, jsonify, request
from flask_bcrypt import Bcrypt
from flask_restful import Api, Resource, reqparse
from flask_talisman import Talisman

from cs188_a3._constants import PROJECT_ROOT
from cs188_a3.db import Database
from cs188_a3.open_meteo import get_weather

_KEYFILE_PATH = os.path.join(PROJECT_ROOT, "MyKey.pem")
_CERTIFICATE_PATH = os.path.join(PROJECT_ROOT, "MyCertificate.crt")

def init_api(app: Flask) -> None:
    api = Api(app)
    api.add_resource(Hello, '/')
    api.add_resource(Locations, '/locations/<int:location_id>')
    api.add_resource(All_Locations, '/all_locations')
    api.add_resource(Profile, '/profile')

def create_app() -> Flask:
    """Create and configure the Flask app."""
    app = Flask(__name__)
    app.config["PREFERRED_URL_SCHEME"] = "https"
    Talisman(app, force_https=True)
    init_api(app)
    @app.teardown_appcontext # closes connections to database when returning from a resource
    def close_db(exception):
        db = g.pop('db', None)
        if db is not None:
            db.conn.close()
    return app

def run_app(debug: bool = True, with_ssl: bool = True) -> None:
    ssl_context = (_CERTIFICATE_PATH, _KEYFILE_PATH) if with_ssl else None
    create_app().run(debug=debug, ssl_context=ssl_context)


def get_db() -> Database:
    if "db" not in g:
        g.db = Database()
    return g.db

def auth_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth = request.authorization
        if auth is None:
            response = jsonify({"message": "Authentication required"})
            response.status_code = 401
            return response
        
        db = get_db()
        if auth.username is None:
            response = jsonify({"message": "Missing username for Authentication"})
            response.status_code = 401
            return response
        hashed_pwd = db.get_password(auth.username)
        valid = hashed_pwd is not None and Bcrypt().check_password_hash(
            hashed_pwd, auth.password
        )
        if not valid:
            response = jsonify({"message": "Invalid credentials"})
            response.status_code = 401
            return response
        
        g.username = auth.username
        return func(*args, **kwargs)
    return wrapper



class Profile(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument(
            "user_name", type=str, required=True,
            help="Username cannot be blank",
        )
        parser.add_argument(
            "pass_word", type=str, required=True,
            help="Password cannot be blank",
        )
        args = parser.parse_args()

        username = args['user_name']
        password = args['pass_word']
        # Hash the password before storing it
        hashed_pwd = Bcrypt().generate_password_hash(password).decode(
            'utf-8'
        )
        db = get_db()
        user_id = db.add_user(username, hashed_pwd)
        if user_id:
            response = jsonify({"message": f"User {username} registered successfully! Your user id is {user_id}"})
            response.status_code = 201
            return response
        else:
            response = jsonify({"message": f"User {username} already exists"})
            response.status_code = 409
            return response
        
    @auth_required
    def delete(self):
        db = get_db()
        db.delete_user(g.username)
        response = jsonify({"message": f"User {g.username} successfully deleted"})
        response.status_code = 200
        return response



class Locations(Resource):
    @auth_required
    def get(self, location_id):
        db = get_db()
        ownership = db.check_ownership(location_id, g.username)

        if ownership == None:
            response = jsonify({"message": f"Location ID {location_id} does not exist"})
            response.status_code = 404
            return response
    
        if ownership == False:
            response = jsonify({"message": f"You are not authorized to access location with ID {location_id}"})
            response.status_code = 403
            return response
        
        latitude, longitude = db.get_coords(g.username, location_id)
        response = jsonify(get_weather(latitude, longitude))
        response.status_code = 200
        return response

    @auth_required
    def patch(self, location_id):
        parser = reqparse.RequestParser()
        parser.add_argument(
            "latitude", type=str, required=True,
            help="Latitude cannot be blank",
        )
        parser.add_argument(
            "longitude", type=str, required=True,
            help="Longitude cannot be blank",
        )
        args = parser.parse_args()
        latitude = args['latitude']
        longitude = args['longitude']

        try:
            float(latitude)
        except ValueError:
            response = jsonify({"message": f"Invalid value for latitude. Expected a float in range between -90 and 90, but was given {latitude}"})
            response.status_code = 400
            return response
        
        try:
            float(longitude)
        except ValueError:
            response = jsonify({"message": f"Invalid value for longitude. Expected a float in range between -90 and 90, but was given {longitude}"})
            response.status_code = 400
            return response
        
        if int(latitude) > 90 or int(latitude) < -90:
            response = jsonify({"message": f"Invalid value for latitude. Expected a float in range between -90 and 90, but was given {latitude}"})
            response.status_code = 400
            return response
        
        if int(longitude) > 180 or int(longitude) < -180:
            response = jsonify({"message": f"Invalid value for longitude. Expected a float in range between -90 and 90, but was given {longitude}"})
            response.status_code = 400
            return response

        db = get_db()

        ownership = db.check_ownership(location_id, g.username)

        if ownership == None:
            response = jsonify({"message": f"Location ID {location_id} does not exist"})
            response.status_code = 404
            return response
    
        if ownership == False:
            response = jsonify({"message": f"You are not authorized to access location with ID {location_id}"})
            response.status_code = 403
            return response
        
        db.update_location(location_id, latitude, longitude, g.username)
        response = jsonify({"message": f"User {g.username}'s location with id {location_id} successfully updated to {latitude}, {longitude}"})
        response.status_code = 200
        return response

    def delete(self, location_id):
        pass



class All_Locations(Resource):
    @auth_required
    def put(self):
        parser = reqparse.RequestParser()
        parser.add_argument(
            "latitude", type=str, required=True,
            help="Latitude cannot be blank",
        )
        parser.add_argument(
            "longitude", type=str, required=True,
            help="Longitude cannot be blank",
        )
        args = parser.parse_args()
        latitude = args['latitude']
        longitude = args['longitude']

        try:
            float(latitude)
        except ValueError:
            response = jsonify({"message": f"Invalid value for latitude. Expected a float in range between -90 and 90, but was given {latitude}"})
            response.status_code = 400
            return response
        
        try:
            float(longitude)
        except ValueError:
            response = jsonify({"message": f"Invalid value for longitude. Expected a float in range between -90 and 90, but was given {longitude}"})
            response.status_code = 400
            return response
        
        if float(latitude) > 90 or float(latitude) < -90:
            response = jsonify({"message": f"Invalid value for latitude. Expected a float in range between -90 and 90, but was given {latitude}"})
            response.status_code = 400
            return response
        
        if float(longitude) > 180 or float(longitude) < -180:
            response = jsonify({"message": f"Invalid value for longitude. Expected a float in range between -90 and 90, but was given {longitude}"})
            response.status_code = 400
            return response
        
        db = get_db()
        db.add_location(g.username, latitude, longitude)
        response = jsonify(
            {"message": f"User {g.username} successfully added location at {latitude}, {longitude}"}
        )
        response.status_code = 201
        return response


    @auth_required
    def get(self):
        db = get_db()
        row = db.get_coords_all(g.username)
        response_message = []
        for i in row:
            latitude, longitude = i[0], i[1]
            response_message.append(get_weather(latitude, longitude))
        response = jsonify(response_message)
        response.status_code = 200
        return response



class Hello(Resource):
# Get is a special method for a resource.
    def get(self):
        response = jsonify(get_weather(41.600664264, -93.651330728)) # coordinates of drake university
        response.status_code = 200
        return response

# class Register(Resource):
#     def post(self):
#         parser = reqparse.RequestParser()
#         parser.add_argument(
#             "user_name", type=str, required=True,
#             help="Username cannot be blank",
#         )
#         parser.add_argument(
#             "pass_word", type=str, required=True,
#             help="Password cannot be blank",
#         )
#         args = parser.parse_args()

#         username = args['user_name']
#         password = args['pass_word']
#         # Hash the password before storing it
#         hashed_pwd = Bcrypt().generate_password_hash(password).decode(
#             'utf-8'
#         )
#         db = get_db()
#         user_id = db.add_user(username, hashed_pwd)
#         if user_id:
#             response = jsonify(
#                 {"message": f"User {username} registered successfully! Your user id is {user_id}"}
#             )
#             response.status_code = 201
#             return response
#         else:
#             return {"message": f"User {username} already exists"}, 409

# class Profile(Resource):
#     @auth_required
#     def get(self, location_id):
#         db = get_db()
#         latitude, longitude = db.get_coords(g.username, location_id)
#         response_message = get_weather(latitude, longitude)
#         return jsonify(response_message)

# class Update(Resource):
#     @auth_required
#     def patch(self):
#         parser = reqparse.RequestParser()
#         parser.add_argument(
#             "latitude", type=str, required=True,
#             help="Latitude cannot be blank",
#         )
#         parser.add_argument(
#             "longitude", type=str, required=True,
#             help="Longitude cannot be blank",
#         )
#         args = parser.parse_args()
#         latitude = args['latitude']
#         longitude = args['longitude']

#         try:
#             float(latitude)
#         except:
#             return {"message": f"Invalid value for latitude. Expected a float in range between -90 and 90, but was given {latitude}"}
#         try:
#             float(longitude)
#         except:
#             return {"message": f"Invalid value for longitude. Expected a float in range between -180 and 180, but was given {longitude}"}

#         if int(latitude) > 90 or int(latitude) < -90:
#             return {"message": f"Invalid value for latitude. Expected a float in range between -90 and 90, but was given {latitude}"}
#         if int(longitude) > 180 or int(longitude) < -180:
#             return {"message": f"Invalid value for longitude. Expected a float in range between -180 and 180, but was given {longitude}"}
        
#         db = get_db()
#         db.add_location(g.username, latitude, longitude)
#         response = jsonify(
#             {"message": f"User {g.username}'s location successfully updated to {latitude}, {longitude}"}
#         )
#         response.status_code = 201
#         return response

# class Delete(Resource):
#     @auth_required
#     def delete(self):
#         db = get_db()
#         db.delete_user(g.username)
#         return {"message": f"User {g.username} successfully deleted"}

# do you want all methods to be on the same path?
# what response code should successful deletion, successful update and invalid inputs provide?
# why error on line 49?
# in db.py, how to use types after function defs?
# why is jsonify not always used?