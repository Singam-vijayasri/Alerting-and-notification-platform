
from flask import Blueprint, request, jsonify
from services.alert_manager import AlertManager
from services.delivery import InAppDelivery, EmailDelivery, SMSDelivery
from models import Alert, db, UserAlertPreference, User, NotificationDelivery
from services.scheduler import ReminderRunner
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/alerts', methods=['POST'])
def create_alert():
    body = request.json
    required = ['title','message','severity']
    for r in required:
        if r not in body:
            return jsonify({'error': f'{r} is required'}), 400
    a = AlertManager.create_alert(title=body['title'], message=body['message'],
                                  severity=body['severity'], delivery_type=body.get('delivery_type','in_app'),
                                  start_time=datetime.fromisoformat(body['start_time']) if body.get('start_time') else None,
                                  expiry_time=datetime.fromisoformat(body['expiry_time']) if body.get('expiry_time') else None,
                                  reminder_enabled=body.get('reminder_enabled', True),
                                  audience_type=body.get('audience_type','org'),
                                  audience_detail=body.get('audience_detail', None))
    return jsonify({'id': a.id, 'title': a.title}), 201

@admin_bp.route('/alerts', methods=['GET'])
def list_alerts():
    # filters: severity, status(active/expired), audience
    q = Alert.query
    severity = request.args.get('severity')
    status = request.args.get('status')
    audience = request.args.get('audience')
    now = datetime.utcnow()
    if severity:
        q = q.filter_by(severity=severity)
    if status == 'active':
        q = q.filter(Alert.start_time <= now).filter((Alert.expiry_time==None)|(Alert.expiry_time>now))
    if status == 'expired':
        q = q.filter(Alert.expiry_time != None).filter(Alert.expiry_time <= now)
    if audience:
        q = q.filter_by(audience_type=audience)
    alerts = q.all()
    out = []
    for a in alerts:
        out.append({'id':a.id,'title':a.title,'severity':a.severity,'audience_type':a.audience_type})
    return jsonify(out)

@admin_bp.route('/alerts/<int:alert_id>', methods=['PUT'])
def update_alert(alert_id):
    body = request.json or {}
    a = AlertManager.update_alert(alert_id, **body)
    if not a:
        return jsonify({'error':'not found'}), 404
    return jsonify({'id':a.id,'title':a.title})

@admin_bp.route('/trigger_reminders', methods=['POST'])
def trigger_reminders():
    # Demo endpoint to run reminder logic (would be cron job in production)
    runner = ReminderRunner()
    stats = runner.run_once()
    return jsonify(stats)
