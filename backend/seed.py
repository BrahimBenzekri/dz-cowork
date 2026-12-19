"""Seed script for DZ-Cowork with realistic demo accounts, rooms, and reservations."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.reservation import Reservation, ReservationStatus
from app.models.room import Room
from app.models.user import User, UserRole
from app.services.pricing_service import calculate_price, is_university_email


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        demo_users = [
            ("Gestionnaire DZ-Cowork", "manager@dzcowork.dz", "Manager123!", UserRole.MANAGER),
            ("Amine Benali", "amine@esi.dz", "Student123!", UserRole.STUDENT),
            ("Yasmine Khelifi", "yasmine.freelance@gmail.com", "Student123!", UserRole.STUDENT),
        ]

        users_by_email: dict[str, User] = {}
        for full_name, email, password, role in demo_users:
            existing = db.scalar(select(User).where(User.email == email))
            if existing is None:
                user = User(
                    full_name=full_name,
                    email=email,
                    hashed_password=hash_password(password),
                    role=role,
                    is_university_email=is_university_email(email),
                )
                db.add(user)
                db.flush()
                users_by_email[email] = user
            else:
                users_by_email[email] = existing

        demo_rooms = [
            {
                "name": "Box Révision Atlas A1",
                "description": "Box calme pour révisions individuelles ou en binôme.",
                "location": "Bibliothèque Centrale - Niveau 1",
                "capacity": 2,
                "hourly_rate_dzd": Decimal("350.00"),
                "equipment": ["Wi-Fi Fibre", "Prises électriques", "Tableau blanc"],
            },
            {
                "name": "Salle Projet Casbah B2",
                "description": "Salle équipée pour réunions d'équipe et soutenances blanches.",
                "location": "Bâtiment Coworking - Niveau 2",
                "capacity": 6,
                "hourly_rate_dzd": Decimal("800.00"),
                "equipment": ["Wi-Fi Fibre", "Écran 4K HDMI", "Tableau blanc", "Climatisation"],
            },
            {
                "name": "Studio Startup Aurès C1",
                "description": "Grand espace collaboratif pour hackathons et ateliers tech.",
                "location": "Incubateur - Rez-de-chaussée",
                "capacity": 12,
                "hourly_rate_dzd": Decimal("1500.00"),
                "equipment": ["Wi-Fi Fibre", "Vidéoprojecteur", "Multiprises", "Café illimité"],
            },
            {
                "name": "Box Focus Sahara A2",
                "description": "Cabine insonorisée idéale pour appels visio et travail concentré.",
                "location": "Bibliothèque Centrale - Niveau 1",
                "capacity": 1,
                "hourly_rate_dzd": Decimal("250.00"),
                "equipment": ["Wi-Fi Fibre", "Insonorisation", "Lampe LED"],
            },
        ]

        rooms_by_name: dict[str, Room] = {}
        for room_data in demo_rooms:
            existing_room = db.scalar(select(Room).where(Room.name == room_data["name"]))
            if existing_room is None:
                room = Room(**room_data)
                db.add(room)
                db.flush()
                rooms_by_name[room.name] = room
            else:
                rooms_by_name[existing_room.name] = existing_room

        # Add one sample upcoming reservation if table is empty
        existing_res_count = db.query(Reservation).count()
        if existing_res_count == 0:
            student = users_by_email["amine@esi.dz"]
            room = rooms_by_name["Salle Projet Casbah B2"]
            next_day = (datetime.now(UTC) + timedelta(days=2)).replace(
                hour=9, minute=0, second=0, microsecond=0
            )
            end_day = next_day + timedelta(hours=2)
            pricing = calculate_price(
                hourly_rate_dzd=room.hourly_rate_dzd,
                start_time=next_day,
                end_time=end_day,
                is_university_user=student.is_university_email,
            )
            db.add(
                Reservation(
                    user_id=student.id,
                    room_id=room.id,
                    start_time=next_day,
                    end_time=end_day,
                    status=ReservationStatus.CONFIRMED,
                    base_price_dzd=pricing.base_price_dzd,
                    total_price_dzd=pricing.total_price_dzd,
                    pricing_note=pricing.pricing_note,
                )
            )

        db.commit()
        print("DZ-Cowork database seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
