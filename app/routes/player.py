from flask import Blueprint, request, jsonify
from app.services.player_service import (
    create_player,
    get_player,
    sell_mineral
)

player_bp = Blueprint("player", __name__, url_prefix="/players")

@player_bp.route("/create", methods=["POST"])
def create():
    data = request.json
    name = data.get("name")

    if not name:
        return jsonify({"error": "Player name is required"}), 400

    return jsonify(create_player(name)), 201


@player_bp.route("/<string:player_id>", methods=["GET"])
def get(player_id):
    player = get_player(player_id)

    if not player:
        return jsonify({"error": "Player not found"}), 404

    return jsonify(player), 200


@player_bp.route("/sell", methods=["POST"])
def sell():
    data = request.json

    result, message = sell_mineral(
        data["player_id"],
        data["mineral"],
        data["quantity"]
    )

    if not result:
        return jsonify({"error": message}), 400

    return jsonify({
        "result": result,
        "message": message
    }), 200
