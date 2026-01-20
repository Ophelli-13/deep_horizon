from flask import Blueprint, jsonify
from app.database.connection import get_db

health_bp = Blueprint("health", __name__)

@health_bp.route("/health", methods=["GET"])
def health_check():
    try:
        db = get_db()
        with db.cursor() as cursor:
            cursor.execute("SELECT 1")
        return jsonify({
            "status": "ok",
            "database": "connected"
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "database": "disconnected",
            "error": str(e)
        }), 500
