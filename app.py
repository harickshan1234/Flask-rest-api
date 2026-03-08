from flask import Flask
from flask_smorest import Api
from resources.item import blue as ItemBluePrint
from resources.store import blue as StoreBluePrint
from resources.tags import blue as TagBluePrint
from resources.user import blue as UserBluePrint
from db import db
from flask import jsonify
from blocklist import BLOCKLIST
from flask_migrate import Migrate
import models
from flask_jwt_extended import JWTManager


def create_app(db_url=None):
    app = Flask(__name__)

    app.config["PROPAGATE_EXCEPTIONS"] = True
    app.config["API_TITLE"] = "store rest api"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.1.1"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui" 
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = "Hari"
    
    jwt = JWTManager(app)
    migrate = Migrate(app,db)


    @jwt.token_in_blocklist_loader
    def check_token_in_blocklist(jwt_header,jwt_payload):
        return jwt_payload["jti"] in BLOCKLIST
    
    @jwt.needs_fresh_token_loader
    def fresh_token_loader(jwt_header,jwt_payload):
        return(
            jsonify({"description":"token is refreshed","message":"access token is refreshed"}),
            401
        )

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header,jwt_payload):
        return(
            jsonify({"description":"token is revoked","message":"error message is revoked"}), 
        )

    @jwt.additional_claims_loader
    def add_claim_to_jwt(identity):
        if identity == 1:
            return {"is_admin":True}
        return {"is_admin":False}

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header,jwt_payload):
        return (
            jsonify({"message":"token is expired","error":"token is expired" }),
            401
        )
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return (
            jsonify({"message":"token is invalid","error":"token is invalid" }),
            401
        )
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return (
            jsonify({"message":"request has no access token","error":"authorization is required"}),
            401
        )

    db.init_app(app)
    api = Api(app)
    


    api.register_blueprint(ItemBluePrint)
    api.register_blueprint(StoreBluePrint)
    api.register_blueprint(TagBluePrint)
    api.register_blueprint(UserBluePrint)

    return app