from flask import Blueprint, request, jsonify
from app.services.equipment_service import buy_upgrade, get_available_store_items
from app.services.player_service import (
    create_player,
    get_player,
    sell_mineral,
    get_full_player_profile,
    get_global_ranking  # Adicionado o import do ranking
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

@player_bp.route("/upgrade", methods=["POST"])
def upgrade():
    data = request.json
    player_id = data.get("player_id")
    equipment_type = data.get("equipment_type")
    if not player_id or not equipment_type:
        return jsonify({"error": "player_id and equipment_type are required"}), 400
    result, message = buy_upgrade(player_id, equipment_type)
    if not result:
        return jsonify({"error": message}), 400
    return jsonify({
        "result": result,
        "message": message
    }), 200

@player_bp.route("/profile/<string:player_id>", methods=["GET"])
def profile(player_id):
    data = get_full_player_profile(player_id)
    if not data:
        return jsonify({"error": "Player not found"}), 404
    return jsonify(data), 200

@player_bp.route("/store/<string:player_id>", methods=["GET"])
def store(player_id):
    items, message = get_available_store_items(player_id)
    if items is None:
        return jsonify({"error": message}), 404
    return jsonify({
        "available_upgrades": items,
        "message": message
    }), 200

# --- NOVA ROTA DE RANKING ADICIONADA ---
@player_bp.route("/ranking", methods=["GET"])
def ranking():
    """Retorna os melhores exploradores do abismo."""
    limit = request.args.get('limit', default=10, type=int)
    data = get_global_ranking(limit)
    return jsonify({
        "status": "success",
        "rankings": data
    }), 200