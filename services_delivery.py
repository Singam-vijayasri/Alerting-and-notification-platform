
"""Delivery strategies: Strategy pattern for channels.
Currently implements InAppDelivery. Email/SMS classes can be added later without changing the core.
"""
from abc import ABC, abstractmethod
from models import NotificationDelivery, db
from datetime import datetime

class DeliveryStrategy(ABC):
    @abstractmethod
    def send(self, alert, user):
        pass

class InAppDelivery(DeliveryStrategy):
    def send(self, alert, user):
        # Create a delivery record for in-app notification
        nd = NotificationDelivery(alert_id=alert.id, user_id=user.id, channel='in_app', delivered_at=datetime.utcnow())
        db.session.add(nd)
        db.session.commit()
        return nd

class EmailDelivery(DeliveryStrategy):
    def send(self, alert, user):
        # stubbed: integrate an email provider
        nd = NotificationDelivery(alert_id=alert.id, user_id=user.id, channel='email', delivered_at=datetime.utcnow())
        db.session.add(nd)
        db.session.commit()
        return nd

class SMSDelivery(DeliveryStrategy):
    def send(self, alert, user):
        # stubbed: integrate an SMS provider
        nd = NotificationDelivery(alert_id=alert.id, user_id=user.id, channel='sms', delivered_at=datetime.utcnow())
        db.session.add(nd)
        db.session.commit()
        return nd
