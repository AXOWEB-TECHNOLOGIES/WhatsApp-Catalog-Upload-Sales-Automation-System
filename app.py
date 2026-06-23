import os
from flask import Flask, jsonify
from config import Config
from db.connection import get_db_connection
from routes.lead_routes import lead_bp
from routes.product_routes import product_bp
from routes.order_routes import order_bp
from routes.webhook_routes import webhook_bp
from apscheduler.schedulers.background import BackgroundScheduler
from jobs.payment_reminder import send_payment_reminders
from jobs.daily_report import generate_daily_report
from utils.logger import logger

def create_app():
    # Validate configurations on start
    Config.validate()

    app = Flask(__name__)
    app.config.from_object(Config)

    # Register API blueprints
    app.register_blueprint(lead_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(webhook_bp)

    @app.route("/health", methods=["GET"])
    def health():
        """
        GET /health
        System health check verifying API and SQLite DB access.
        """
        try:
            with get_db_connection() as conn:
                conn.execute("SELECT 1")
            return jsonify({"status": "ok", "database": "connected"}), 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return jsonify({"status": "error", "message": "Database is unreachable"}), 500

    # Global HTTP Error Handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "error": "Bad Request",
            "message": getattr(error, 'description', 'Invalid input format or body.')
        }), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Not Found",
            "message": "The requested API endpoint does not exist."
        }), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        logger.error(f"Server Error occurred: {error}")
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred on the server. Please check the logs."
        }), 500

    # Initialize APScheduler (prevent running twice in debug mode reloader)
    if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        scheduler = BackgroundScheduler()
        # Schedule payment reminders to run every hour
        scheduler.add_job(
            send_payment_reminders, 
            "interval", 
            hours=1, 
            id="payment_reminder_job", 
            replace_existing=True
        )
        # Schedule daily reports to run every day at 11:30 PM (23:30)
        scheduler.add_job(
            generate_daily_report, 
            "cron", 
            hour=23, 
            minute=30, 
            id="daily_report_job", 
            replace_existing=True
        )
        scheduler.start()
        logger.info("APScheduler background jobs scheduled successfully.")

    return app

app = create_app()

if __name__ == "__main__":
    # Runs the Flask server on local port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
