from app import app
from models import db, User, Train
from werkzeug.security import generate_password_hash

# Initialize the database and seed initial data
with app.app_context():
    db.create_all()

    # Create admin if not exists
    if not User.query.filter_by(email='admin@rail.com').first():
        admin = User(
            name='Admin',
            email='admin@rail.com',
            password=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)

    # Add some sample trains
    if Train.query.count() == 0:
        trains = [
            Train(name='Express 101', source='Delhi', destination='Mumbai', departure='08:00', arrival='20:00', seats=100),
            Train(name='Superfast 202', source='Chennai', destination='Bangalore', departure='09:30', arrival='13:00', seats=80),
            Train(name='Intercity 303', source='Kolkata', destination='Patna', departure='06:45', arrival='12:00', seats=90)
        ]
        db.session.add_all(trains)

    db.session.commit()
    print("✅ Database initialized with admin and sample trains.")
