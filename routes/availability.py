from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from models import Reservation, Barber

availability_bp = Blueprint("availability", __name__, url_prefix="/api/dostepnosc")

BLOCKING_STATUSES = ("oczekujaca", "potwierdzona")


@availability_bp.route("/sprawdz_barber", methods=["GET"])
def sprawdz_barber():
    """
    Zwraca zajęte przedziały czasowe barbera w danym dniu.

    Parametry:
      barber_id  – id barbera
      data       – YYYY-MM-DD
    """
    barber_id = request.args.get("barber_id", type=int)
    data_str = request.args.get("data", "")

    if not barber_id or not data_str:
        return jsonify({"error": "Wymagane parametry: barber_id, data"}), 400

    try:
        day = datetime.strptime(data_str, "%Y-%m-%d")
    except ValueError:
        return jsonify({"error": "Nieprawidłowy format daty. Użyj YYYY-MM-DD"}), 400

    day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day.replace(hour=23, minute=59, second=59, microsecond=999999)

    reservations = Reservation.query.filter(
        Reservation.barber_id == barber_id,
        Reservation.status.in_(BLOCKING_STATUSES),
        Reservation.data_czas >= day_start,
        Reservation.data_czas <= day_end,
    ).order_by(Reservation.data_czas).all()

    zajete = []
    for r in reservations:
        duration = sum(s.czas_trwania for s in r.uslugi) or 30
        zajete.append({
            "rezerwacja_id": r.id,
            "od": r.data_czas.strftime("%H:%M"),
            "do": (r.data_czas + timedelta(minutes=duration)).strftime("%H:%M"),
        })

    return jsonify({
        "barber_id": barber_id,
        "data": data_str,
        "zajete": zajete,
    })


@availability_bp.route("/sprawdz_termin", methods=["GET"])
def sprawdz_termin():
    """
    Zwraca listę wolnych barberów w danym terminie.

    Parametry:
      data_czas       – ISO 8601, np. 2026-06-10T10:00:00
      czas_trwania    – czas trwania usługi w minutach (int)
    """
    data_czas_str = request.args.get("data_czas", "")
    czas_trwania = request.args.get("czas_trwania", type=int)

    if not data_czas_str or not czas_trwania:
        return jsonify({"error": "Wymagane parametry: data_czas, czas_trwania"}), 400

    if czas_trwania <= 0:
        return jsonify({"error": "czas_trwania musi być większy od 0"}), 400

    try:
        start = datetime.fromisoformat(data_czas_str)
    except ValueError:
        return jsonify({"error": "Nieprawidłowy format daty. Użyj ISO 8601 (np. 2026-06-10T10:00:00)"}), 400

    end = start + timedelta(minutes=czas_trwania)

    # Pobierz wszystkich barberów
    wszyscy = Barber.query.all()

    # Pobierz jednym zapytaniem wszystkie kolidujące rezerwacje w tym oknie czasowym
    kolizje = Reservation.query.filter(
        Reservation.status.in_(BLOCKING_STATUSES),
        Reservation.data_czas < end,
    ).all()

    # Wyznacz barber_id z kolizją
    zajeci_ids = set()
    for r in kolizje:
        r_duration = sum(s.czas_trwania for s in r.uslugi) or 30
        r_end = r.data_czas + timedelta(minutes=r_duration)
        if r.data_czas < end and r_end > start:
            zajeci_ids.add(r.barber_id)

    wolni = [b.to_dict() for b in wszyscy if b.id not in zajeci_ids]

    return jsonify({
        "data_czas": start.isoformat(),
        "koniec": end.isoformat(),
        "czas_trwania": czas_trwania,
        "wolni_barberzy": wolni,
    })
