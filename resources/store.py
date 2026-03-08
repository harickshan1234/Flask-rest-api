import uuid
from flask import request
from flask.views import MethodView
from flask_smorest import abort,Blueprint
from schemas import StoreSchema
from db import db
from models import StoreModel
from sqlalchemy.exc import IntegrityError,SQLAlchemyError

blue = Blueprint("stores",__name__,description="operation on store")


@blue.route("/store/<string:store_id>")
class Store(MethodView):
    @blue.response(200,StoreSchema)
    def get(self,store_id):
        # Fetch from the database
        store = StoreModel.query.get_or_404(store_id)
        return store

    def delete(self,store_id):
        store = StoreModel.query.get_or_404(store_id)
        db.session.delete(store)
        db.session.commit()
        return {"message":"store deleted"}

@blue.route("/store")
class StoreList(MethodView):
    @blue.response(200,StoreSchema(many=True))
    def get(self):
        return StoreModel.query.all()
    @blue.arguments(StoreSchema)
    @blue.response(200,StoreSchema)
    def create_product(self,store_data):
        new_store = StoreModel(**store_data)
        try:
            db.session.add(new_store)
            db.commit()
        except IntegrityError:
            abort (400,message="an error occured ")
        except SQLAlchemyError:
            abort(500,message="internal server error")

        return new_store, 201