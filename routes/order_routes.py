from flask import Blueprint, request, jsonify
from services.order_service import OrderService
from utils.validators import validate_json_payload

order_bp = Blueprint("orders", __name__)

@order_bp.route("/create-order", methods=["POST"])
def create_order():
    """
    POST /create-order
    Create a new order for a lead.
    Body: { "lead_id": 1, "product_id": 2 }
    """
    data = request.get_json(silent=True)
    valid, msg = validate_json_payload(data, ["lead_id", "product_id"])
    if not valid:
        return jsonify({"error": msg}), 400

    try:
        order = OrderService.create_order(int(data["lead_id"]), int(data["product_id"]))
        return jsonify(order), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@order_bp.route("/orders", methods=["GET"])
def list_orders():
    """
    GET /orders
    List all orders in the system.
    """
    try:
        orders = OrderService.get_all_orders()
        return jsonify(orders), 200
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@order_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    """
    GET /orders/<id>
    Retrieve details of a single order.
    """
    try:
        order = OrderService.get_order_by_id(order_id)
        if not order:
            return jsonify({"error": f"Order with ID {order_id} not found"}), 404
        return jsonify(order), 200
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@order_bp.route("/orders/<int:order_id>/status", methods=["PUT"])
def update_order_status(order_id):
    """
    PUT /orders/<id>/status
    Update the status of an order (e.g., to 'paid', 'shipped').
    Body: { "status": "paid" }
    """
    data = request.get_json(silent=True)
    valid, msg = validate_json_payload(data, ["status"])
    if not valid:
        return jsonify({"error": msg}), 400

    status = data["status"].strip()
    try:
        success = OrderService.update_order_status(order_id, status)
        if not success:
            return jsonify({"error": "Order not found or status not changed"}), 404
        return jsonify({"status": "ok", "message": f"Order {order_id} status updated to {status}"}), 200
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500
