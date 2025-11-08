from flask import Flask, jsonify
from flask_restful import Api, Resource, reqparse, abort
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
api = Api(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///car_catalog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app) // database

class Car(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    make = db.Column(db.String(80), nullable=False)
    model = db.Column(db.String(80), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

with app.app_context():
    db.create_all()

car_parser = reqparse.RequestParser()
car_parser.add_argument('make', type=str, required=True, help="Make of the car is required")
car_parser.add_argument('model', type=str, required=True, help="Model of the car is required")
car_parser.add_argument('year', type=int, required=True, help="Year of the car is required")
car_parser.add_argument('price', type=float, required=True, help="Price of the car is required")

def abort_if_car_doesnt_exist(car_id):
    car = Car.query.get(car_id)
    if not car:
        abort(404, message=f"Car {car_id} doesn't exist")

class CarResource(Resource):
    def get(self, car_id):
        abort_if_car_doesnt_exist(car_id)
        car = Car.query.get(car_id)
        return jsonify({'id': car.id, 'make': car.make, 'model': car.model, 'year': car.year, 'price': car.price})

    def put(self, car_id):
        abort_if_car_doesnt_exist(car_id)
        args = car_parser.parse_args()
        car = Car.query.get(car_id)
        car.make = args['make']
        car.model = args['model']
        car.year = args['year']
        car.price = args['price']
        db.session.commit()
        return jsonify({'message': 'Car updated successfully'})

    def delete(self, car_id):
        abort_if_car_doesnt_exist(car_id)
        car = Car.query.get(car_id)
        db.session.delete(car)
        db.session.commit()
        return jsonify({'message': 'Car deleted successfully'})

class CarListResource(Resource):
    def get(self):
        cars = Car.query.all()
        return jsonify([{'id': car.id, 'make': car.make, 'model': car.model, 'year': car.year, 'price': car.price} for car in cars])

    def post(self):
        args = car_parser.parse_args()
        car = Car(make=args['make'], model=args['model'], year=args['year'], price=args['price'])
        db.session.add(car)
        db.session.commit()
        return jsonify({'message': 'Car added successfully', 'id': car.id})

api.add_resource(CarListResource, '/cars')
api.add_resource(CarResource, '/cars/<int:car_id>')

if __name__ == '__main__':
    app.run(debug=True)
