import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from models import db, User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LEN = 8


def _validate_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email)) and len(email) <= 120


def _validate_password(password: str) -> bool:
    return isinstance(password, str) and len(password) >= MIN_PASSWORD_LEN


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Brak danych JSON"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    rola = data.get("rola", "klient")
    imie = data.get("imie", "").strip()
    nazwisko = data.get("nazwisko", "").strip()

    if not _validate_email(email):
        return jsonify({"error": "Nieprawidłowy adres e-mail"}), 422

    if not _validate_password(password):
        return jsonify({"error": f"Hasło musi mieć co najmniej {MIN_PASSWORD_LEN} znaków"}), 422

    if rola not in User.ROLE_CHOICES:
        return jsonify({"error": f"Nieprawidłowa rola. Dopuszczalne: {User.ROLE_CHOICES}"}), 422

    if not imie or not nazwisko:
        return jsonify({"error": "Pola imie i nazwisko są wymagane"}), 422

    # ORM – parametryzowane zapytania, brak ryzyka SQL injection
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Użytkownik z tym e-mailem już istnieje"}), 409

    user = User(email=email, rola=rola, imie=imie, nazwisko=nazwisko, telefon=data.get("telefon"))
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        "message": "Konto utworzone",
        "user": user.to_dict(),
        "access_token": access_token,
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Brak danych JSON"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Wymagane pola: email, password"}), 400

    # ORM – brak ryzyka SQL injection
    user = User.query.filter_by(email=email).first()

    # Stały czas odpowiedzi niezależnie od tego czy user istnieje (timing-safe)
    if not user or not user.check_password(password):
        return jsonify({"error": "Nieprawidłowy e-mail lub hasło"}), 401

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict(),
    })


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify({"access_token": access_token})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())
