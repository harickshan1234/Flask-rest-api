import uuid
from flask import request
from flask.views import MethodView
from flask_smorest import abort,Blueprint
from models import ItemModel
from db import db
from sqlalchemy.exc import SQLAlchemyError
from flask_jwt_extended import jwt_required
from flask_jwt_extended import get_jwt

from schemas import ItemSchema,ItemUpdate,StoreSchema

blue = Blueprint("items",__name__,description="operation on items")


@blue.route("/item/<string:item_id>")
class Item(MethodView):
    @jwt_required()
    @blue.response(200,ItemSchema)
    def get(self,item_id):
       # Fetch from the database instead of a dictionary
        item = ItemModel.query.get_or_404(item_id)
        return item
    @jwt_required()
    def delete(self,item_id):
        jwt = get_jwt()
        if not jwt.get("is_admin"):
            abort(401,message="admin privilage")

        item = ItemModel.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        return {"message": "Item deleted"}
    @jwt_required()
    @blue.arguments(ItemUpdate)
    @blue.response(200,ItemSchema)
    def update(self,item_data,item_id):
       
        item = ItemModel.query.get_or_404(item_id)
        if item:
            item.price = item_data["price"]
            item.name = item_data["name"]
        else:
            item = ItemModel(**item_data)

        db.session.add(item)
        db.session.commit()
    
        return item
    

@blue.route("/item")
@jwt_required()
class ItemList(MethodView):
    @blue.response(200,ItemSchema(many=True))
    def get(self):
        return ItemModel.query.all() 
    @jwt_required()
    @blue.arguments(ItemSchema)
    @blue.response(201,ItemSchema)
    def create_item(self,item_data):
        item = ItemModel(**item_data)
        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500,message="an error occured")

        return item ,201




