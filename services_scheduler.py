
"""Reminder runner: encapsulates reminder logic so it can be triggered by a cron job
or manually for demo via an API endpoint."""
from models import Alert, UserAlertPreference, NotificationDelivery, db, User
from services.delivery import InAppDelivery, EmailDelivery, SMSDelivery
from datetime import datetime, date, timedelta, timezone

class ReminderRunner:
    def __init__(self):
        # map delivery type to strategy class
        self.strategies = {
            'in_app': InAppDelivery(),
            'email': EmailDelivery(),
            'sms': SMSDelivery()
        }

    def _should_deliver(self, alert, user, pref):
        now = datetime.utcnow()
        # not started yet or expired
        if alert.start_time and alert.start_time > now:
            return False
        if alert.expiry_time and alert.expiry_time <= now:
            return False
        if not alert.reminder_enabled:
            return False
        # check snooze: if pref.is_snoozed_until is today or in future, skip
        if pref and pref.is_snoozed_until:
            if pref.is_snoozed_until >= date.today():
                return False
        # check last delivered time and frequency
        if pref and pref.last_delivered_at:
            next_allowed = pref.last_delivered_at + timedelta(minutes=alert.reminder_frequency_minutes)
            if next_allowed > now:
                return False
        return True

    def run_once(self):
        delivered = 0
        alerts = Alert.query.filter_by(reminder_enabled=True).all()
        for alert in alerts:
            # resolve audience simple: org/team/users based on fields
            users = []
            if alert.audience_type == 'org':
                users = User.query.all()
            elif alert.audience_type == 'team':
                ids = [int(x.strip()) for x in (alert.audience_detail or '').split(',') if x.strip()]
                users = User.query.filter(User.team_id.in_(ids)).all()
            elif alert.audience_type == 'users':
                ids = [int(x.strip()) for x in (alert.audience_detail or '').split(',') if x.strip()]
                users = User.query.filter(User.id.in_(ids)).all()
            for u in users:
                pref = UserAlertPreference.query.filter_by(user_id=u.id, alert_id=alert.id).first()
                if not pref:
                    pref = UserAlertPreference(user_id=u.id, alert_id=alert.id)
                    db.session.add(pref)
                    db.session.commit()
                if self._should_deliver(alert, u, pref):
                    strategy = self.strategies.get(alert.delivery_type, InAppDelivery())
                    strategy.send(alert, u)
                    pref.last_delivered_at = datetime.utcnow()
                    db.session.commit()
                    delivered += 1
        return {'delivered': delivered}
