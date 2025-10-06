
from flask import Flask, request, jsonify
from models import db, init_db, User, Team, Alert, NotificationDelivery, UserAlertPreference
from controllers.admin import admin_bp
from controllers.user import user_bp
from analytics import analytics_bp
from seed import seed_data

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///alerts.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(user_bp, url_prefix='/user')
app.register_blueprint(analytics_bp, url_prefix='')

@app.before_first_request
def setup():
    init_db(app)
    seed_data()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
