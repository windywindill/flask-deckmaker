from lib.db import db

class Card(db.Model):
    __tablename__ = 'cards'

    id = db.Column(db.Integer, primary_key = True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    name = db.Column(db.String, nullable = False)
    civilization = db.Column(db.String, nullable = False)
    power = db.Column(db.String, nullable = True)
    cost = db.Column(db.Integer, nullable = False)
    race_name = db.Column(db.String, nullable = True)
    card_effect = db.Column(db.String, nullable = True)
    image = db.Column(db.String, nullable=True)

    category = db.relationship('Category', uselist=False)