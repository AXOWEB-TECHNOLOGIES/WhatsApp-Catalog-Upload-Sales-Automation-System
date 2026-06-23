from flask import Blueprint, jsonify
from services.product_service import ProductService

product_bp = Blueprint("products", __name__)

@product_bp.route("/products", methods=["GET"])
def list_products():
    """
    GET /products
    Lists all products in the catalog.
    """
    try:
        products = ProductService.get_all_products()
        return jsonify(products), 200
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@product_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    """
    GET /products/<id>
    Fetches details of a single product.
    """
    try:
        product = ProductService.get_product_by_id(product_id)
        if not product:
            return jsonify({"error": f"Product with ID {product_id} not found"}), 404
        return jsonify(product), 200
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500
