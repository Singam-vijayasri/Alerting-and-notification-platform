
from flask import Blueprint, jsonify
from models import Alert, NotificationDelivery, UserAlertPreference, db
analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/analytics', methods=['GET'])
def analytics():
    total_alerts = Alert.query.count()
    delivered = db.session.query(NotificationDelivery).count()
    read = db.session.query(NotificationDelivery).filter_by(was_read=True).count()
    snoozed_counts = db.session.query(UserAlertPreference.alert_id, db.func.count(UserAlertPreference.id)).filter(UserAlertPreference.is_snoozed_until!=None).group_by(UserAlertPreference.alert_id).all()
    severity_breakdown = db.session.query(Alert.severity, db.func.count(Alert.id)).group_by(Alert.severity).all()
    return jsonify({
        'total_alerts': total_alerts,
        'delivered': delivered,
        'read': read,
        'snoozed_counts': [{ 'alert_id':a,'count':c } for (a,c) in snoozed_counts],
        'severity_breakdown': [{ 'severity':s,'count':c } for (s,c) in severity_breakdown]
    })
