from db import db 

item_id = db.Column(db.Integer,db.ForeignKey("items.id"))
tag_id = db.Column(db.Integer,db.ForeignKey("tags.id"))

class ItemModel(db.Model):
    __tablename__ = "items"

    id = db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String,nullable=False)
    description = db.Column(db.String)
    price = db.Column(db.Numeric(10,2),nullable=False)
    store_id = db.Column(db.Integer,db.ForeignKey("stores.id"),nullable=False)
    store = db.relationship("StoreModel",back_populates="stores")

    tags = db.relationship("TagModel", secondary="item_tags", back_populates="items")