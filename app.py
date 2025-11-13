from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///travel_agency.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


MONGO_URI = os.environ.get(
    'MONGO_URI',
    'mongodb://localhost:27017'
)
MONGO_DBNAME = os.environ.get('MONGO_DBNAME', 'travel_agency')
mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client.get_database(MONGO_DBNAME)


class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password = db.Column(db.String(255), nullable=False)


class Bus(db.Model):
    __tablename__ = 'buses'
    bus_id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(120), nullable=False)
    destination = db.Column(db.String(120), nullable=False)
    fare = db.Column(db.Float, nullable=False)
    seats = db.Column(db.Integer, nullable=False)
    time = db.Column(db.String(50), nullable=False)


class Booking(db.Model):
    __tablename__ = 'bookings'
    booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.bus_id'), nullable=False)
    seat_no = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    payment_status = db.Column(db.String(20), nullable=False)

    user = db.relationship('User')
    bus = db.relationship('Bus')


class Car(db.Model):
    __tablename__ = 'cars'
    car_id = db.Column(db.Integer, primary_key=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    source = db.Column(db.String(120), nullable=False)
    destination = db.Column(db.String(120), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(20), nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    price_per_seat = db.Column(db.Float, nullable=False)

    driver = db.relationship('User')


class Ride(db.Model):
    __tablename__ = 'rides'
    ride_id = db.Column(db.Integer, primary_key=True)
    car_id = db.Column(db.Integer, db.ForeignKey('cars.car_id'), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    seats_booked = db.Column(db.Integer, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)

    car = db.relationship('Car')
    passenger = db.relationship('User')


class TourPackage(db.Model):
    __tablename__ = 'tour_packages'
    tour_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    locations = db.Column(db.String(500), nullable=False)
    duration = db.Column(db.String(100), nullable=False)
    cost_with_guide = db.Column(db.Float, nullable=False)
    cost_without_guide = db.Column(db.Float, nullable=False)


class TourBooking(db.Model):
    __tablename__ = 'tour_bookings'
    tour_booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    tour_id = db.Column(db.Integer, db.ForeignKey('tour_packages.tour_id'), nullable=False)
    guide_required = db.Column(db.Boolean, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)

    user = db.relationship('User')
    tour = db.relationship('TourPackage')


class Guide(db.Model):
    __tablename__ = 'guides'
    guide_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    experience = db.Column(db.String(120), nullable=False)
    rating = db.Column(db.Float, nullable=False)


class Payment(db.Model):
    __tablename__ = 'payments'
    payment_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.booking_id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), nullable=False)

    booking = db.relationship('Booking')


def seed():
    if not User.query.filter_by(email='demo@user.com').first():
        user = User(name='Demo User', email='demo@user.com', phone='9999999999', password='demo')
        db.session.add(user)
        db.session.commit()
    if not Bus.query.first():
        buses = [
            Bus(source='City A', destination='City B', fare=300.0, seats=40, time='08:00'),
            Bus(source='City A', destination='City B', fare=350.0, seats=40, time='14:00'),
            Bus(source='City B', destination='City A', fare=320.0, seats=40, time='18:00'),
        ]
        db.session.add_all(buses)
        db.session.commit()
    if not TourPackage.query.first():
        tours = [
            TourPackage(title='Beach Escape', locations='Beach City, Lighthouse', duration='3 days', cost_with_guide=12000.0, cost_without_guide=9000.0),
            TourPackage(title='Hill Adventure', locations='Hill Town, Waterfalls', duration='4 days', cost_with_guide=18000.0, cost_without_guide=14000.0),
        ]
        db.session.add_all(tours)
        db.session.commit()
    if not Guide.query.first():
        guides = [
            Guide(name='Anita Rao', experience='5 years', rating=4.6),
            Guide(name='Rohit Sen', experience='8 years', rating=4.8),
        ]
        db.session.add_all(guides)
        db.session.commit()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/mongo-health')
def mongo_health():
    try:
        mongo_client.admin.command('ping')
        collections = mongo_db.list_collection_names()
        return f"MongoDB OK. DB: {MONGO_DBNAME}. Collections: {', '.join(collections) if collections else 'None'}"
    except Exception as e:
        return (f"MongoDB error: {e}", 500)


@app.route('/buses', methods=['GET', 'POST'])
def buses():
    results = []
    if request.method == 'POST':
        source = request.form.get('source')
        destination = request.form.get('destination')
        date = request.form.get('date')
        results = Bus.query.filter(
            func.lower(Bus.source) == func.lower(source),
            func.lower(Bus.destination) == func.lower(destination)
        ).all()
        return render_template('buses.html', results=results, date=date, source=source, destination=destination)
    return render_template('buses.html', results=results)


@app.route('/bus/<int:bus_id>/book', methods=['GET', 'POST'])
def book_bus(bus_id):
    bus = Bus.query.get_or_404(bus_id)
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        seats = request.form.get('seats')
        date = request.form.get('date')
        method = request.form.get('method')

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(name=name, email=email, phone=phone, password='password')
            db.session.add(user)
            db.session.commit()

        seat_no = seats
        booking = Booking(user_id=user.user_id, bus_id=bus.bus_id, seat_no=seat_no, date=date, payment_status='Paid')
        db.session.add(booking)
        db.session.commit()

        amount = float(bus.fare) * len([s for s in seat_no.split(',') if s.strip()])
        payment = Payment(booking_id=booking.booking_id, amount=amount, method=method or 'Card', status='Success')
        db.session.add(payment)
        db.session.commit()

        try:
            logs = mongo_db.get_collection('activity_logs')
            logs.insert_one({
                'action': 'bus_booked',
                'user_email': email,
                'booking_id': booking.booking_id,
                'bus_id': bus.bus_id,
                'seats': seat_no,
                'date': date,
                'amount': amount,
                'method': method or 'Card',
                'ts': datetime.utcnow()
            })
        except Exception as _:
            pass

        flash('Bus booked successfully', 'success')
        return redirect(url_for('booking_summary', booking_id=booking.booking_id))

    date = request.args.get('date', '')
    return render_template('bus_booking.html', bus=bus, date=date)


@app.route('/booking/<int:booking_id>')
def booking_summary(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    payment = Payment.query.filter_by(booking_id=booking_id).first()
    return render_template('booking_summary.html', booking=booking, payment=payment)


@app.route('/rides', methods=['GET', 'POST'])
def rides():
    if request.method == 'POST':
        driver_name = request.form.get('driver_name')
        driver_email = request.form.get('driver_email')
        driver_phone = request.form.get('driver_phone')
        source = request.form.get('source')
        destination = request.form.get('destination')
        date = request.form.get('date')
        time = request.form.get('time')
        seats = int(request.form.get('available_seats') or '1')
        price = float(request.form.get('price_per_seat') or '0')

        driver = User.query.filter_by(email=driver_email).first()
        if not driver:
            driver = User(name=driver_name, email=driver_email, phone=driver_phone, password='password')
            db.session.add(driver)
            db.session.commit()

        car = Car(driver_id=driver.user_id, source=source, destination=destination, date=date, time=time, available_seats=seats, price_per_seat=price)
        db.session.add(car)
        db.session.commit()
        try:
            logs = mongo_db.get_collection('activity_logs')
            logs.insert_one({
                'action': 'ride_posted',
                'driver_email': driver_email,
                'car_id': car.car_id,
                'source': source,
                'destination': destination,
                'date': date,
                'time': time,
                'available_seats': seats,
                'price_per_seat': price,
                'ts': datetime.utcnow()
            })
        except Exception as _:
            pass
        flash('Ride posted', 'success')
        return redirect(url_for('rides'))

    available_rides = Car.query.order_by(Car.date.desc()).all()
    return render_template('rides.html', rides=available_rides)


@app.route('/rides/<int:car_id>/book', methods=['GET', 'POST'])
def book_ride(car_id):
    car = Car.query.get_or_404(car_id)
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        seats_booked = int(request.form.get('seats_booked') or '1')

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(name=name, email=email, phone=phone, password='password')
            db.session.add(user)
            db.session.commit()

        total_cost = seats_booked * float(car.price_per_seat)
        ride = Ride(car_id=car.car_id, passenger_id=user.user_id, seats_booked=seats_booked, total_cost=total_cost)
        db.session.add(ride)
        car.available_seats = max(0, car.available_seats - seats_booked)
        db.session.commit()

        try:
            logs = mongo_db.get_collection('activity_logs')
            logs.insert_one({
                'action': 'ride_booked',
                'passenger_email': email,
                'ride_id': ride.ride_id,
                'car_id': car.car_id,
                'seats_booked': seats_booked,
                'total_cost': total_cost,
                'ts': datetime.utcnow()
            })
        except Exception as _:
            pass

        flash('Ride booked', 'success')
        return redirect(url_for('ride_summary', ride_id=ride.ride_id))

    return render_template('ride_book.html', car=car)


@app.route('/ride/<int:ride_id>')
def ride_summary(ride_id):
    ride = Ride.query.get_or_404(ride_id)
    return render_template('ride_summary.html', ride=ride)


@app.route('/tours')
def tours():
    tours = TourPackage.query.all()
    guides = Guide.query.order_by(Guide.rating.desc()).all()
    return render_template('tours.html', tours=tours, guides=guides)


@app.route('/tours/<int:tour_id>/book', methods=['GET', 'POST'])
def book_tour(tour_id):
    tour = TourPackage.query.get_or_404(tour_id)
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        members = int(request.form.get('members') or '1')
        guide_required = request.form.get('guide_required') == 'on'

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(name=name, email=email, phone=phone, password='password')
            db.session.add(user)
            db.session.commit()

        base_cost = tour.cost_with_guide if guide_required else tour.cost_without_guide
        total_cost = base_cost  # flat package cost; could multiply by members in future
        booking = TourBooking(user_id=user.user_id, tour_id=tour.tour_id, guide_required=guide_required, total_cost=total_cost)
        db.session.add(booking)
        db.session.commit()

        try:
            logs = mongo_db.get_collection('activity_logs')
            logs.insert_one({
                'action': 'tour_booked',
                'user_email': email,
                'tour_booking_id': booking.tour_booking_id,
                'tour_id': tour.tour_id,
                'guide_required': guide_required,
                'total_cost': total_cost,
                'ts': datetime.utcnow()
            })
        except Exception as _:
            pass

        flash('Tour booked', 'success')
        return redirect(url_for('tour_summary', tour_booking_id=booking.tour_booking_id))

    return render_template('tour_book.html', tour=tour)


@app.route('/tour-booking/<int:tour_booking_id>')
def tour_summary(tour_booking_id):
    booking = TourBooking.query.get_or_404(tour_booking_id)
    return render_template('tour_summary.html', booking=booking)


def setup():
    with app.app_context():
        db.create_all()
        seed()


# Ensure DB is initialized both locally and on WSGI servers (e.g., Render gunicorn)
setup()


if __name__ == '__main__':
    setup()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
