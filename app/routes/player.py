from flask import Blueprint, request, jsonify
from app.services.player_service import create_player, get_player

player_bp = Blueprint("player", __name__, url_prefix="/players")

@player_bp.route("/create", methods=["POST"])
def create():
    data = request.json
    name = data.get("name")

    if not name:
        return jsonify({"error": "Player name is required"}), 400

    result = create_player(name)
    return jsonify(result), 201


@player_bp.route("/<string:player_id>", methods=["GET"])
def get(player_id):
    player = get_player(player_id)

    if not player:
        return jsonify({"error": "Player not found"}), 404

    return jsonify(player), 200
