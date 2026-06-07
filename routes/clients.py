from flask import Blueprint, request, jsonify
from models import db, Client

clients_bp = Blueprint("clients", __name__, url_prefix="/api/klienci")


@clients_bp.route("", methods=["GET"])
def get_all():
    clients = Client.query.all()
    return jsonify([c.to_dict() for c in clients])


@clients_bp.route("/<int:client_id>", methods=["GET"])
def get_one(client_id):
    client = Client.query.get_or_404(client_id)
    return jsonify(client.to_dict())


@clients_bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    if not data or not data.get("imie") or not data.get("nazwisko"):
        return jsonify({"error": "Pola imie i nazwisko są wymagane"}), 400

    client = Client(
        imie=data["imie"],
        nazwisko=data["nazwisko"],
        telefon=data.get("telefon"),
        email=data.get("email"),
    )
    db.session.add(client)
    db.session.commit()
    return jsonify(client.to_dict()), 201


@clients_bp.route("/<int:client_id>", methods=["PUT"])
def update(client_id):
    client = Client.query.get_or_404(client_id)
    data = request.get_json()
    if not data:
        return jsonify({"error": "Brak danych"}), 400

    client.imie = data.get("imie", client.imie)
    client.nazwisko = data.get("nazwisko", client.nazwisko)
    client.telefon = data.get("telefon", client.telefon)
    client.email = data.get("email", client.email)

    db.session.commit()
    return jsonify(client.to_dict())


@clients_bp.route("/<int:client_id>", methods=["DELETE"])
def delete(client_id):
    client = Client.query.get_or_404(client_id)
    db.session.delete(client)
    db.session.commit()
    return jsonify({"message": "Klient usunięty"}), 200
