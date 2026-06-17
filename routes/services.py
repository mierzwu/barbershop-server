from flask import Blueprint, request, jsonify
from models import db, Service

services_bp = Blueprint("services", __name__, url_prefix="/api/uslugi")


@services_bp.route("", methods=["GET"])
def get_all():
    services = Service.query.all()
    return jsonify([s.to_dict() for s in services])

