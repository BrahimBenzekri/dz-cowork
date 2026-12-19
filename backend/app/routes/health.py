from datetime import UTC, datetime

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "dz-cowork-api",
        "timestamp": datetime.now(UTC).isoformat(),
    }
