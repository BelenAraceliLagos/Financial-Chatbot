from sqlalchemy import Column, Integer, Float, String
from sqlalchemy import ForeignKey

from app.database.connection import Base


class Credit(Base):

    __tablename__ = "credits"

    id = Column(Integer, primary_key=True, index=True)

    user_name = Column(String)

    amount = Column(Float)

    months = Column(Integer)

    salary = Column(Float)

    status = Column(String, default="Pendiente")

    signed = Column(String, default="No")

    signed_by = Column(String, nullable=True)

    user_id = Column(
    Integer,
    ForeignKey("users.id")
    )