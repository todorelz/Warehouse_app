from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()
class Product(db.Model):
    __tablename__='products'
    id = db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String(100), unique=True)

    purchases =db.relationship(
        "Purchase",
        back_populates='product',
        cascade='all, delete-orphan',
        )
    sales =db.relationship(
        "Sell",
        back_populates='product',
        cascade='all, delete-orphan',
        )
    def __repr__(self):
        return f'Product({self.id}, {self.name})'
        
class Purchase(db.Model):
    __tablename__ ='purchases'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    price = db.Column(db.Float)
    quantity = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    product = db.relationship("Product", back_populates='purchases') #ta sama nazwa co w back_populates (l.12)

    def __repr__(self):
        return f'Purchase({self.id},{self.product}, {self.price}, {self.quantity})'
    
class Sell(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    price = db.Column(db.Float)
    quantity = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now())

    product = db.relationship("Product", back_populates='sales')
    
    def __repr__(self):
        return f'Sales({self.id}, {self.product}, {self.price}, {self.quantity})'    