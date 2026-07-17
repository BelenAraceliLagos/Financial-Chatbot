from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from fastapi.security import HTTPBearer

from jose import jwt

from app.database.connection import SessionLocal

from app.models.credit_model import Credit
from app.models.user import User

from app.routes.auth_routes import (
    SECRET_KEY,
    ALGORITHM
)

router = APIRouter(
    prefix="/credits",
    tags=["Credits"]
)

security = HTTPBearer()


# =========================================
# DATABASE
# =========================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# =========================================
# GET USER CREDITS
# =========================================

@router.get("/")
def get_credits(
    credentials=Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    email = payload.get("sub")

    user = db.query(User).filter(
        User.email == email
    ).first()

    credits = db.query(Credit).filter(
        Credit.user_id == user.id
    ).all()

    return credits