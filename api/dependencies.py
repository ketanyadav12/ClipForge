"""
Phase 1 dev-mode dependency injection.
No real auth yet -- Phase 3 adds JWT + registration.
All requests run as a single dev user.
"""
import logging
from sqlalchemy.orm import Session
from api.db.session import get_db
from api.models.user import User
from fastapi import Depends

logger = logging.getLogger(__name__)

DEV_USER_ID = "dev-user-00000000-0000-0000-0000-000000000001"


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Dev mode: return or lazily create the single dev user."""
    user = db.query(User).filter(User.id == DEV_USER_ID).first()
    if not user:
        user = User(
            id=DEV_USER_ID,
            email="dev@clipforge.local",
            password_hash="dev-mode-no-real-password",
            credits=9999,
            is_admin=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info("Created dev user")
    return user
