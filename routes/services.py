from flask import Blueprint, request, jsonify
from models import db, Service

services_bp = Blueprint("services", __name__, url_prefix="/api/uslugi")


@services_bp.route("", methods=["GET"])
def get_all():
    services = Service.query.all()
    return jsonify([s.to_dict() for s in services])


@services_bp.route("/<int:service_id>", methods=["GET"])
def get_one(service_id):
    service = Service.query.get_or_404(service_id)
    return jsonify(service.to_dict())


@services_bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    if not data or not data.get("nazwa") or data.get("cena") is None or data.get("czas_trwania") is None:
        return jsonify({"error": "Pola nazwa, cena i czas_trwania są wymagane"}), 400

    rodzaj = data.get("rodzaj")
    if rodzaj not in Service.RODZAJ_CHOICES:
        return jsonify({"error": f"Pole rodzaj jest wymagane. Dopuszczalne: {Service.RODZAJ_CHOICES}"}), 422

    service = Service(
        nazwa=data["nazwa"],
        rodzaj=rodzaj,
        cena=data["cena"],
        czas_trwania=data["czas_trwania"],
    )
    db.session.add(service)
    db.session.commit()
    return jsonify(service.to_dict()), 201


@services_bp.route("/<int:service_id>", methods=["PUT"])
def update(service_id):
    service = Service.query.get_or_404(service_id)
    data = request.get_json()
    if not data:
        return jsonify({"error": "Brak danych"}), 400

    service.nazwa = data.get("nazwa", service.nazwa)
    service.cena = data.get("cena", service.cena)
    service.czas_trwania = data.get("czas_trwania", service.czas_trwania)

    if "rodzaj" in data:
        if data["rodzaj"] not in Service.RODZAJ_CHOICES:
            return jsonify({"error": f"Nieprawidłowy rodzaj. Dopuszczalne: {Service.RODZAJ_CHOICES}"}), 422
        service.rodzaj = data["rodzaj"]

    db.session.commit()
    return jsonify(service.to_dict())


@services_bp.route("/<int:service_id>", methods=["DELETE"])
def delete(service_id):
    service = Service.query.get_or_404(service_id)
    db.session.delete(service)
    db.session.commit()
    return jsonify({"message": "Usługa usunięta"}), 200
