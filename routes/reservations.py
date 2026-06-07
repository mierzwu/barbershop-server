from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db, Reservation, User, Barber, Service

reservations_bp = Blueprint("reservations", __name__, url_prefix="/api/rezerwacje")

MAX_USLUGI = 2


def _resolve_uslugi(usluga_ids):
    """Zwraca listę obiektów Service lub None jeśli któryś nie istnieje."""
    if not isinstance(usluga_ids, list) or not (1 <= len(usluga_ids) <= MAX_USLUGI):
        return None, f"Pole usluga_ids musi być listą z 1 lub {MAX_USLUGI} elementami"
    uslugi = []
    for uid in usluga_ids:
        s = Service.query.get(uid)
        if not s:
            return None, f"Usługa o id={uid} nie istnieje"
        uslugi.append(s)
    return uslugi, None


@reservations_bp.route("", methods=["GET"])
def get_all():
    status = request.args.get("status")
    barber_id = request.args.get("barber_id", type=int)
    klient_id = request.args.get("klient_id", type=int)

    query = Reservation.query
    if status:
        query = query.filter_by(status=status)
    if barber_id:
        query = query.filter_by(barber_id=barber_id)
    if klient_id:
        query = query.filter_by(klient_id=klient_id)

    reservations = query.order_by(Reservation.data_czas).all()
    return jsonify([r.to_dict() for r in reservations])


@reservations_bp.route("/<int:reservation_id>", methods=["GET"])
def get_one(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    return jsonify(reservation.to_dict())


@reservations_bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    required = ("klient_id", "barber_id", "usluga_ids", "data_czas")
    if not data or not all(data.get(f) for f in required):
        return jsonify({"error": f"Wymagane pola: {', '.join(required)}"}), 400

    if not User.query.get(data["klient_id"]):
        return jsonify({"error": "Użytkownik nie istnieje"}), 404
    if not Barber.query.get(data["barber_id"]):
        return jsonify({"error": "Barber nie istnieje"}), 404

    uslugi, err = _resolve_uslugi(data["usluga_ids"])
    if err:
        return jsonify({"error": err}), 400

    status = data.get("status", "oczekujaca")
    if status not in Reservation.STATUS_CHOICES:
        return jsonify({"error": f"Nieprawidłowy status. Dopuszczalne: {Reservation.STATUS_CHOICES}"}), 400

    try:
        data_czas = datetime.fromisoformat(data["data_czas"])
    except ValueError:
        return jsonify({"error": "Nieprawidłowy format daty. Użyj ISO 8601 (np. 2026-06-07T10:00:00)"}), 400

    reservation = Reservation(
        klient_id=data["klient_id"],
        barber_id=data["barber_id"],
        data_czas=data_czas,
        status=status,
        notatki=data.get("notatki"),
        uslugi=uslugi,
    )
    db.session.add(reservation)
    db.session.commit()
    return jsonify(reservation.to_dict()), 201


@reservations_bp.route("/<int:reservation_id>", methods=["PUT"])
def update(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    data = request.get_json()
    if not data:
        return jsonify({"error": "Brak danych"}), 400

    if "data_czas" in data:
        try:
            reservation.data_czas = datetime.fromisoformat(data["data_czas"])
        except ValueError:
            return jsonify({"error": "Nieprawidłowy format daty"}), 400

    if "status" in data:
        if data["status"] not in Reservation.STATUS_CHOICES:
            return jsonify({"error": f"Nieprawidłowy status. Dopuszczalne: {Reservation.STATUS_CHOICES}"}), 400
        reservation.status = data["status"]

    reservation.notatki = data.get("notatki", reservation.notatki)

    if "klient_id" in data:
        if not User.query.get(data["klient_id"]):
            return jsonify({"error": "Użytkownik nie istnieje"}), 404
        reservation.klient_id = data["klient_id"]

    if "barber_id" in data:
        if not Barber.query.get(data["barber_id"]):
            return jsonify({"error": "Barber nie istnieje"}), 404
        reservation.barber_id = data["barber_id"]

    if "usluga_ids" in data:
        uslugi, err = _resolve_uslugi(data["usluga_ids"])
        if err:
            return jsonify({"error": err}), 400
        reservation.uslugi = uslugi

    db.session.commit()
    return jsonify(reservation.to_dict())


@reservations_bp.route("/<int:reservation_id>", methods=["DELETE"])
def delete(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    db.session.delete(reservation)
    db.session.commit()
    return jsonify({"message": "Rezerwacja usunięta"}), 200
