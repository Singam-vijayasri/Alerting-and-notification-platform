
# Alerting & Notification Platform (MVP)

Lightweight alerting & notification backend (MVP) built with clear OOP design and extensibility in mind.
This codebase implements:
- Admin APIs: create/update/list alerts
- User APIs: fetch alerts, mark read/unread, snooze alert
- Reminder logic (demo trigger endpoint that simulates the 2-hour reminders)
- Visibility: organization, team, user
- Seed data for teams and users
- Analytics endpoint (aggregated metrics)

## Design highlights
- **Strategy Pattern** for notification delivery channels (In-App implemented; Email/SMS pluggable)
- **Observer-like** model for delivering notifications to subscribed users (visibility-driven)
- **State Pattern** for user-specific alert state (read/unread/snoozed)
- Clean separation between Alert management, Delivery, and UserPreferences

## How to use (local)
1. Create and activate a virtualenv (recommended).
2. Install requirements: `pip install -r requirements.txt`
3. Initialize DB and seed data: `python seed.py`
4. Run the app: `python app.py`
5. Use the API endpoints described below. A demo endpoint `/admin/trigger_reminders` simulates the 2-hour reminder job.

## Endpoints (summary)
### Admin
- `POST /admin/alerts` - Create alert
- `PUT  /admin/alerts/<alert_id>` - Update alert
- `GET  /admin/alerts` - List alerts (query params: severity, status, audience)
- `POST /admin/trigger_reminders` - Simulate reminder run (for demo)

### User
- `GET  /user/<user_id>/alerts` - Fetch active alerts for user
- `POST /user/<user_id>/alerts/<alert_id>/snooze` - Snooze alert for today
- `POST /user/<user_id>/alerts/<alert_id>/read` - Mark as read
- `POST /user/<user_id>/alerts/<alert_id>/unread` - Mark as unread
- `GET  /analytics` - Aggregated metrics (admin)

## Notes
- This is an MVP. Email/SMS delivery classes are stubbed and can be implemented easily.
- Reminder frequency is default 2 hours; the trigger endpoint demonstrates the logic that would normally be invoked by a scheduler/cron.

