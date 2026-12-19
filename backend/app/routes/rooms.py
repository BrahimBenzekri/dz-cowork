from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_manager
from app.models.user import User
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate
from app.services.room_service import RoomService

router = APIRouter(prefix="/api/rooms", tags=["Rooms"])


@router.get("", response_model=list[RoomResponse])
def list_rooms(
    active_only: bool = Query(default=True),
    min_capacity: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
) -> list[RoomResponse]:
    rooms = RoomService(db).list_rooms(active_only=active_only, min_capacity=min_capacity)
    return [RoomResponse.model_validate(room) for room in rooms]


@router.get("/available", response_model=list[RoomResponse])
def search_available_rooms(
    start_time: datetime = Query(..., description="ISO-8601 start datetime"),
    end_time: datetime = Query(..., description="ISO-8601 end datetime"),
    min_capacity: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db),
) -> list[RoomResponse]:
    rooms = RoomService(db).search_available_rooms(
        start_time=start_time,
        end_time=end_time,
        min_capacity=min_capacity,
    )
    return [RoomResponse.model_validate(room) for room in rooms]


@router.get("/{room_id}", response_model=RoomResponse)
def get_room(room_id: int, db: Session = Depends(get_db)) -> RoomResponse:
    room = RoomService(db).get_room(room_id)
    return RoomResponse.model_validate(room)


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(
    payload: RoomCreate,
    _manager: User = Depends(require_manager),
    db: Session = Depends(get_db),
) -> RoomResponse:
    room = RoomService(db).create_room(payload)
    return RoomResponse.model_validate(room)


@router.patch("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: int,
    payload: RoomUpdate,
    _manager: User = Depends(require_manager),
    db: Session = Depends(get_db),
) -> RoomResponse:
    room = RoomService(db).update_room(room_id, payload)
    return RoomResponse.model_validate(room)


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(
    room_id: int,
    _manager: User = Depends(require_manager),
    db: Session = Depends(get_db),
) -> Response:
    RoomService(db).delete_room(room_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
