
"""Alert management: creation, update, audience resolution"""
from models import Alert, db, User, Team, UserAlertPreference
import json
from datetime import datetime, date

class AlertManager:
    @staticmethod
    def create_alert(title, message, severity, delivery_type='in_app', start_time=None, expiry_time=None, reminder_enabled=True, audience_type='org', audience_detail=None, reminder_frequency_minutes=120):
        start_time = start_time or datetime.utcnow()
        a = Alert(title=title, message=message, severity=severity, delivery_type=delivery_type,
                  start_time=start_time, expiry_time=expiry_time, reminder_enabled=reminder_enabled,
                  audience_type=audience_type, audience_detail=audience_detail, reminder_frequency_minutes=reminder_frequency_minutes)
        db.session.add(a)
        db.session.commit()
        return a

    @staticmethod
    def update_alert(alert_id, **kwargs):
        a = Alert.query.get(alert_id)
        if not a:
            return None
        for k,v in kwargs.items():
            if hasattr(a, k):
                setattr(a, k, v)
        db.session.commit()
        return a

    @staticmethod
    def resolve_audience(alert):
        """Return list of User objects who should receive the alert based on audience."""
        if alert.audience_type == 'org':
            return User.query.all()
        elif alert.audience_type == 'team':
            # audience_detail expected to be team id or comma-separated ids
            ids = [int(x.strip()) for x in (alert.audience_detail or '').split(',') if x.strip()]
            return User.query.filter(User.team_id.in_(ids)).all()
        elif alert.audience_type == 'users':
            ids = [int(x.strip()) for x in (alert.audience_detail or '').split(',') if x.strip()]
            return User.query.filter(User.id.in_(ids)).all()
        return []
