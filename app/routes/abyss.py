from flask import Blueprint, jsonify
from app.services.abyss_service import descend

abyss_bp = Blueprint("abyss", __name__, url_prefix="/abyss")

@abyss_bp.route("/descend/<string:player_id>", methods= ["POST"])

def descend_route(player_id):
    result, message = descend(player_id)

    if result is None:
        return jsonify({
            "erro":message
        }), 400
    
    return jsonify({
        "result": result,
        "narrative": message
    }), 200