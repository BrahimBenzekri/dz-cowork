from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password
from app.models.room import Room
from app.models.user import User, UserRole


def _create_user(db: Session, email: str, role: UserRole = UserRole.STUDENT) -> tuple[User, str]:
    user = User(
        full_name="Test User",
        email=email,
        hashed_password=hash_password("Password123!"),
        role=role,
        is_university_email=email.endswith(".dz"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(subject=str(user.id), role=user.role.value)
    return user, token


def test_health_endpoint(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"


def test_register_login_and_me_flow(client: TestClient) -> None:
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sara Student",
            "email": "sara@esi.dz",
            "password": "StrongPassword123!",
        },
    )
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["user"]["is_university_email"] is True
    assert reg_data["user"]["role"] == "student"

    login_res = client.post(
        "/api/auth/login",
        json={"email": "sara@esi.dz", "password": "StrongPassword123!"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "sara@esi.dz"


def test_room_creation_enforces_manager_rbac(client: TestClient, db_session: Session) -> None:
    _, student_token = _create_user(db_session, "student1@gmail.com", UserRole.STUDENT)
    _, manager_token = _create_user(db_session, "admin@dzcowork.dz", UserRole.MANAGER)

    payload = {
        "name": "Box Test 1",
        "description": "Quiet study room",
        "location": "Campus A",
        "capacity": 4,
        "hourly_rate_dzd": "600.00",
        "equipment": ["Wi-Fi", "Whiteboard"],
    }

    forbidden_res = client.post(
        "/api/rooms",
        json=payload,
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert forbidden_res.status_code == 403

    ok_res = client.post(
        "/api/rooms",
        json=payload,
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    assert ok_res.status_code == 201
    assert ok_res.json()["name"] == "Box Test 1"


def test_reservation_anti_overlap_quota_and_ownership(
    client: TestClient,
    db_session: Session,
) -> None:
    _, token_a = _create_user(db_session, "usera@esi.dz", UserRole.STUDENT)
    _, token_b = _create_user(db_session, "userb@gmail.com", UserRole.STUDENT)

    room = Room(
        name="Salle Concurrence",
        location="Campus B",
        capacity=4,
        hourly_rate_dzd=Decimal("500.00"),
        equipment=["Wi-Fi"],
    )
    db_session.add(room)
    db_session.commit()
    db_session.refresh(room)

    # Pick a non-holiday future Monday
    future_day = datetime.now(UTC) + timedelta(days=10)
    while future_day.weekday() != 0:
        future_day += timedelta(days=1)

    slot1_start = future_day.replace(hour=14, minute=0, second=0, microsecond=0)
    slot1_end = slot1_start + timedelta(hours=2)

    # User A books 14:00-16:00 -> 201
    res1 = client.post(
        "/api/reservations",
        json={
            "room_id": room.id,
            "start_time": slot1_start.isoformat(),
            "end_time": slot1_end.isoformat(),
        },
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res1.status_code == 201
    res1_id = res1.json()["id"]

    # User B tries overlapping slot 15:00-17:00 -> 409 Conflict
    conflict_res = client.post(
        "/api/reservations",
        json={
            "room_id": room.id,
            "start_time": (slot1_start + timedelta(hours=1)).isoformat(),
            "end_time": (slot1_start + timedelta(hours=3)).isoformat(),
        },
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert conflict_res.status_code == 409

    # User B cannot cancel User A's reservation -> 403 Forbidden
    forbidden_cancel = client.patch(
        f"/api/reservations/{res1_id}/cancel",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert forbidden_cancel.status_code == 403

    # User A books a 2nd active slot -> 201, then a 3rd -> 409 Quota exceeded
    slot2_start = slot1_start + timedelta(days=1)
    res2 = client.post(
        "/api/reservations",
        json={
            "room_id": room.id,
            "start_time": slot2_start.isoformat(),
            "end_time": (slot2_start + timedelta(hours=1)).isoformat(),
        },
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res2.status_code == 201

    slot3_start = slot1_start + timedelta(days=2)
    res3 = client.post(
        "/api/reservations",
        json={
            "room_id": room.id,
            "start_time": slot3_start.isoformat(),
            "end_time": (slot3_start + timedelta(hours=1)).isoformat(),
        },
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert res3.status_code == 409
