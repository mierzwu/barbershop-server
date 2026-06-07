from flask import Blueprint, jsonify
from models import Barber, Service

public_bp = Blueprint("public", __name__, url_prefix="/api/publiczne")


@public_bp.route("", methods=["GET"])
def get_public_data():
    barbers = Barber.query.all()
    services = Service.query.all()
    return jsonify({
        "barberzy": [b.to_dict() for b in barbers],
        "uslugi": [s.to_dict() for s in services],
    })
