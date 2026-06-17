from flask import Blueprint, request, jsonify
from models import db, Barber

barbers_bp = Blueprint("barbers", __name__, url_prefix="/api/barberzy")


@barbers_bp.route("", methods=["GET"])
def get_all():
    barbers = Barber.query.all()
    return jsonify([b.to_dict() for b in barbers])

