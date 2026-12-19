from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.pricing_service import is_university_email


class AuthService:
    def __init__(self, db: Session) -> None:
        self.user_repo = UserRepository(db)

    def register(self, payload: RegisterRequest) -> TokenResponse:
        normalized_email = payload.email.lower()
        if self.user_repo.get_by_email(normalized_email) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )

        user = User(
            full_name=payload.full_name.strip(),
            email=normalized_email,
            hashed_password=hash_password(payload.password),
            role=UserRole.STUDENT,
            is_university_email=is_university_email(normalized_email),
        )
        created = self.user_repo.create(user)
        token = create_access_token(subject=str(created.id), role=created.role.value)
        return TokenResponse(access_token=token, user=UserResponse.model_validate(created))

    def login(self, payload: LoginRequest) -> TokenResponse:
        user = self.user_repo.get_by_email(payload.email.lower())
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        token = create_access_token(subject=str(user.id), role=user.role.value)
        return TokenResponse(access_token=token, user=UserResponse.model_validate(user))
