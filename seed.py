
"""Seed data: creates teams, users, and sample alerts for testing visibility"""
from models import db, Team, User, Alert, UserAlertPreference
from datetime import datetime, timedelta
def seed_data():
    if Team.query.count() > 0:
        return
    t1 = Team(name='Engineering')
    t2 = Team(name='Marketing')
    db.session.add_all([t1,t2])
    db.session.commit()
    u1 = User(name='Alice', team_id=t1.id)
    u2 = User(name='Bob', team_id=t1.id)
    u3 = User(name='Carol', team_id=t2.id)
    db.session.add_all([u1,u2,u3])
    db.session.commit()
    # sample alerts
    a1 = Alert(title='System Maintenance', message='Planned maintenance in 1 hour', severity='Info',
               delivery_type='in_app', start_time=datetime.utcnow()-timedelta(hours=1), expiry_time=datetime.utcnow()+timedelta(days=1),
               audience_type='org', reminder_enabled=True)
    a2 = Alert(title='Deploy Pause', message='Hold on deployments today', severity='Warning',
               delivery_type='in_app', start_time=datetime.utcnow()-timedelta(hours=2), expiry_time=datetime.utcnow()+timedelta(days=1),
               audience_type='team', audience_detail=str(t1.id), reminder_enabled=True)
    db.session.add_all([a1,a2])
    db.session.commit()
