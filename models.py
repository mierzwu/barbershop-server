from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "uzytkownicy"

    ROLE_CHOICES = ("admin", "barber", "klient")

    id = db.Column(db.Integer, primary_key=True)
    imie = db.Column(db.String(50), nullable=False)
    nazwisko = db.Column(db.String(50), nullable=False)
    telefon = db.Column(db.String(20))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rola = db.Column(db.String(20), nullable=False, default="klient")
    data_rejestracji = db.Column(db.DateTime, default=datetime.utcnow)

    rezerwacje = db.relationship("Reservation", back_populates="klient", lazy=True)

    def set_password(self, plaintext: str):
        self.password_hash = bcrypt.hashpw(
            plaintext.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, plaintext: str) -> bool:
        return bcrypt.checkpw(
            plaintext.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def to_dict(self):
        return {
            "id": self.id,
            "imie": self.imie,
            "nazwisko": self.nazwisko,
            "telefon": self.telefon,
            "email": self.email,
            "rola": self.rola,
            "data_rejestracji": self.data_rejestracji.isoformat(),
        }

# Tabela pośrednia rezerwacja <-> usługi (wiele-do-wielu)
rezerwacja_uslugi = db.Table(
    "rezerwacja_uslugi",
    db.Column("rezerwacja_id", db.Integer, db.ForeignKey("rezerwacje.id"), primary_key=True),
    db.Column("usluga_id", db.Integer, db.ForeignKey("uslugi.id"), primary_key=True),
)


class Barber(db.Model):
    __tablename__ = "barberzy"

    id = db.Column(db.Integer, primary_key=True)
    imie = db.Column(db.String(50), nullable=False)
    nazwisko = db.Column(db.String(50), nullable=False)

    rezerwacje = db.relationship("Reservation", back_populates="barber", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "imie": self.imie,
            "nazwisko": self.nazwisko,
        }


class Service(db.Model):
    __tablename__ = "uslugi"

    RODZAJ_CHOICES = ("wlosy", "broda")

    id = db.Column(db.Integer, primary_key=True)
    nazwa = db.Column(db.String(100), nullable=False)
    rodzaj = db.Column(db.String(20), nullable=False)  # wlosy / broda
    cena = db.Column(db.Float, nullable=False)
    czas_trwania = db.Column(db.Integer, nullable=False)  # minuty

    def to_dict(self):
        return {
            "id": self.id,
            "nazwa": self.nazwa,
            "rodzaj": self.rodzaj,
            "cena": self.cena,
            "czas_trwania": self.czas_trwania,
        }


class Reservation(db.Model):
    __tablename__ = "rezerwacje"

    STATUS_CHOICES = ("oczekujaca", "potwierdzona", "anulowana", "zakonczona")

    id = db.Column(db.Integer, primary_key=True)
    klient_id = db.Column(db.Integer, db.ForeignKey("uzytkownicy.id"), nullable=False)
    barber_id = db.Column(db.Integer, db.ForeignKey("barberzy.id"), nullable=False)
    data_czas = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="oczekujaca")
    notatki = db.Column(db.Text)
    data_utworzenia = db.Column(db.DateTime, default=datetime.utcnow)

    klient = db.relationship("User", back_populates="rezerwacje")
    barber = db.relationship("Barber", back_populates="rezerwacje")
    uslugi = db.relationship("Service", secondary=rezerwacja_uslugi, lazy="subquery")

    def to_dict(self):
        return {
            "id": self.id,
            "klient_id": self.klient_id,
            "barber_id": self.barber_id,
            "data_czas": self.data_czas.isoformat(),
            "status": self.status,
            "notatki": self.notatki,
            "data_utworzenia": self.data_utworzenia.isoformat(),
            "klient": self.klient.to_dict() if self.klient else None,
            "barber": self.barber.to_dict() if self.barber else None,
            "uslugi": [s.to_dict() for s in self.uslugi],
        }
