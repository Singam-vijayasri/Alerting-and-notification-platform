
from flask import Blueprint, jsonify, request
from models import User, Alert, UserAlertPreference, NotificationDelivery, db
from datetime import date, datetime
user_bp = Blueprint('user', __name__)

@user_bp.route('/<int:user_id>/alerts', methods=['GET'])
def fetch_alerts(user_id):
    # fetch active alerts and user's preference state
    now = datetime.utcnow()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error':'user not found'}), 404
    alerts = Alert.query.filter(Alert.start_time <= now).filter((Alert.expiry_time==None)|(Alert.expiry_time>now)).all()
    res = []
    for a in alerts:
        # audience resolution
        allowed = False
        if a.audience_type == 'org':
            allowed = True
        elif a.audience_type == 'team' and user.team_id:
            ids = [int(x.strip()) for x in (a.audience_detail or '').split(',') if x.strip()]
            if user.team_id in ids:
                allowed = True
        elif a.audience_type == 'users':
            ids = [int(x.strip()) for x in (a.audience_detail or '').split(',') if x.strip()]
            if user.id in ids:
                allowed = True
        if not allowed:
            continue
        pref = UserAlertPreference.query.filter_by(user_id=user.id, alert_id=a.id).first()
        res.append({'alert_id':a.id,'title':a.title,'message':a.message,'severity':a.severity,'is_read': bool(pref.is_read) if pref else False, 'is_snoozed_until': pref.is_snoozed_until.isoformat() if (pref and pref.is_snoozed_until) else None})
    return jsonify(res)

@user_bp.route('/<int:user_id>/alerts/<int:alert_id>/snooze', methods=['POST'])
def snooze_alert(user_id, alert_id):
    # snooze for today
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error':'user not found'}), 404
    pref = UserAlertPreference.query.filter_by(user_id=user.id, alert_id=alert_id).first()
    if not pref:
        pref = UserAlertPreference(user_id=user.id, alert_id=alert_id)
        db.session.add(pref)
    pref.is_snoozed_until = date.today()  # snoozed for today
    db.session.commit()
    return jsonify({'snoozed_until': pref.is_snoozed_until.isoformat()}), 200

@user_bp.route('/<int:user_id>/alerts/<int:alert_id>/read', methods=['POST'])
def mark_read(user_id, alert_id):
    user = User.query.get(user_id)
    pref = UserAlertPreference.query.filter_by(user_id=user.id, alert_id=alert_id).first()
    if not pref:
        pref = UserAlertPreference(user_id=user.id, alert_id=alert_id)
        db.session.add(pref)
    pref.is_read = True
    db.session.commit()
    return jsonify({'status':'ok'})

@user_bp.route('/<int:user_id>/alerts/<int:alert_id>/unread', methods=['POST'])
def mark_unread(user_id, alert_id):
    user = User.query.get(user_id)
    pref = UserAlertPreference.query.filter_by(user_id=user.id, alert_id=alert_id).first()
    if not pref:
        pref = UserAlertPreference(user_id=user.id, alert_id=alert_id)
        db.session.add(pref)
    pref.is_read = False
    db.session.commit()
    return jsonify({'status':'ok'})
