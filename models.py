
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, time, timedelta

db = SQLAlchemy()

def init_db(app):
    with app.app_context():
        db.create_all()

class Team(db.Model):
    __tablename__ = 'teams'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, unique=True, nullable=False)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=True)
    team = db.relationship('Team', backref='members')

class Alert(db.Model):
    __tablename__ = 'alerts'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    message = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String, nullable=False)  # Info / Warning / Critical
    delivery_type = db.Column(db.String, nullable=False, default='in_app')  # in_app, email, sms
    start_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    expiry_time = db.Column(db.DateTime, nullable=True)
    reminder_enabled = db.Column(db.Boolean, default=True)
    reminder_frequency_minutes = db.Column(db.Integer, default=120)  # default every 2 hours
    audience_type = db.Column(db.String, nullable=False, default='org')  # org / team / users
    audience_detail = db.Column(db.String, nullable=True)  # JSON or CSV user ids or team ids

class NotificationDelivery(db.Model):
    __tablename__ = 'deliveries'
    id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(db.Integer, db.ForeignKey('alerts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    delivered_at = db.Column(db.DateTime, default=datetime.utcnow)
    channel = db.Column(db.String, nullable=False)  # in_app, email, sms
    was_read = db.Column(db.Boolean, default=False)

class UserAlertPreference(db.Model):
    __tablename__ = 'user_alert_preferences'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    alert_id = db.Column(db.Integer, db.ForeignKey('alerts.id'), nullable=False)
    is_snoozed_until = db.Column(db.Date, nullable=True)  # snoozed for day (date)
    is_read = db.Column(db.Boolean, default=False)
    last_delivered_at = db.Column(db.DateTime, nullable=True)
