from flask import Blueprint, request, jsonify
from services.lead_service import LeadService
from utils.validators import validate_phone, validate_json_payload

lead_bp = Blueprint("leads", __name__)

@lead_bp.route("/create-lead", methods=["POST"])
def create_lead():
    """
    POST /create-lead
    Creates a new lead or updates status if exists. Triggers WhatsApp greeting.
    Body: { "name": "John Doe", "phone": "+14155238886", "status": "new" }
    """
    data = request.get_json(silent=True)
    valid, msg = validate_json_payload(data, ["name", "phone"])
    if not valid:
        return jsonify({"error": msg}), 400
        
    phone = data["phone"].strip()
    if not validate_phone(phone):
        return jsonify({
            "error": "Invalid phone number format. Must be international E.164 format (e.g. +14155238886)"
        }), 400

    status = data.get("status", "new")
    try:
        lead = LeadService.create_or_update_lead(data["name"], phone, status, send_greeting=True)
        return jsonify(lead), 201
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@lead_bp.route("/leads", methods=["GET"])
def list_leads():
    """
    GET /leads
    Lists all leads.
    """
    leads = LeadService.get_all_leads()
    return jsonify(leads), 200

@lead_bp.route("/leads/<int:lead_id>", methods=["GET"])
def get_lead(lead_id):
    """
    GET /leads/<id>
    Fetches details of a lead.
    """
    lead = LeadService.get_lead_by_id(lead_id)
    if not lead:
        return jsonify({"error": f"Lead with ID {lead_id} not found"}), 404
    return jsonify(lead), 200

@lead_bp.route("/leads/<int:lead_id>/status", methods=["PUT"])
def update_lead_status(lead_id):
    """
    PUT /leads/<id>/status
    Updates the status of a lead.
    Body: { "status": "contacted" }
    """
    data = request.get_json(silent=True)
    valid, msg = validate_json_payload(data, ["status"])
    if not valid:
        return jsonify({"error": msg}), 400

    status = data["status"].strip()
    success = LeadService.update_lead_status(lead_id, status)
    if not success:
        return jsonify({"error": "Lead not found or status not changed"}), 404

    return jsonify({"status": "ok", "message": f"Lead {lead_id} status updated to {status}"}), 200
