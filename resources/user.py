from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError
from passlib.hash import pbkdf2_sha256
from flask_jwt_extended import create_access_token,jwt_required,create_refresh_token,get_jwt_identity  
from flask_jwt_extended import get_jwt
from blocklist import BLOCKLIST

from db import db
from models import TagModel, StoreModel ,ItemModel,UserModel
from schemas import TagSchema,ItemSchema,TagAndItemSchema,UserSchema

blue = Blueprint("Users", "users", description="Operations on users")

@blue.route("/register")
class UserRegister(MethodView):
    @blue.response(201,UserSchema)
    @blue.arguments(UserSchema)
    def post(self,post_data):
        if UserModel.query.filter(UserModel.username == post_data["username"]).first():
            abort(409,message="this user already exists")

        user = UserModel(
            username = post_data["username"],
            password = pbkdf2_sha256.hash(post_data["password"]),
        )

        db.session.add(user)
        db.session.commit()

        return {"message":"new user is created successfully"},201
    

@blue.route("/login")
class login(MethodView):
    @blue.arguments(UserSchema)
    def post(self,user_data):
        user = UserModel.query.filter(UserModel.username == user_data["username"]).first()
        if user and pbkdf2_sha256.verify(user_data["password"],user.password):
            access_token = create_access_token(identity=user.id)
            refresh_token = create_refresh_token(identity=user.id)
            return {"access_token": access_token,"refresh_token":refresh_token}
        abort(401,message="Invalid credentials")

@blue.route("/refresh")
class RefreshToken(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        current_user = get_jwt_identity()
        new_refresh_token =  create_refresh_token(identity=current_user,fresh=False)
        jti = get_jwt()["jti"]
        BLOCKLIST.add(jti)
        return{"access_token":new_refresh_token},200



@blue.route("/logout")
class Logout(MethodView):
    @jwt_required()
    def post(self):
        jti = get_jwt()["jti"]
        BLOCKLIST.add(jti)
        return {"message":"successfully logged out"}




@blue.route("/user/<int:user_id>")
class User(MethodView):
    @blue.response(200, UserSchema)
    def get(self, user_id):
        user = UserModel.query.get_or_404(user_id)
        return user
    @jwt_required()
    def delete(self,user_id):
        user = UserModel.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return {"message":"user has been deleted successfully"},201