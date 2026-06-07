from flask import Blueprint, request, jsonify
from models import db, Barber

barbers_bp = Blueprint("barbers", __name__, url_prefix="/api/barberzy")


@barbers_bp.route("", methods=["GET"])
def get_all():
    barbers = Barber.query.all()
    return jsonify([b.to_dict() for b in barbers])


@barbers_bp.route("/<int:barber_id>", methods=["GET"])
def get_one(barber_id):
    barber = Barber.query.get_or_404(barber_id)
    return jsonify(barber.to_dict())


@barbers_bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    if not data or not data.get("imie") or not data.get("nazwisko"):
        return jsonify({"error": "Pola imie i nazwisko są wymagane"}), 400

    barber = Barber(
        imie=data["imie"],
        nazwisko=data["nazwisko"],
        telefon=data.get("telefon"),
        email=data.get("email"),
        specjalizacja=data.get("specjalizacja"),
        aktywny=data.get("aktywny", True),
    )
    db.session.add(barber)
    db.session.commit()
    return jsonify(barber.to_dict()), 201


@barbers_bp.route("/<int:barber_id>", methods=["PUT"])
def update(barber_id):
    barber = Barber.query.get_or_404(barber_id)
    data = request.get_json()
    if not data:
        return jsonify({"error": "Brak danych"}), 400

    barber.imie = data.get("imie", barber.imie)
    barber.nazwisko = data.get("nazwisko", barber.nazwisko)
    barber.telefon = data.get("telefon", barber.telefon)
    barber.email = data.get("email", barber.email)
    barber.specjalizacja = data.get("specjalizacja", barber.specjalizacja)
    barber.aktywny = data.get("aktywny", barber.aktywny)

    db.session.commit()
    return jsonify(barber.to_dict())


@barbers_bp.route("/<int:barber_id>", methods=["DELETE"])
def delete(barber_id):
    barber = Barber.query.get_or_404(barber_id)
    db.session.delete(barber)
    db.session.commit()
    return jsonify({"message": "Barber usunięty"}), 200
