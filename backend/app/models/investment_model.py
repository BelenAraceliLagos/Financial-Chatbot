from sqlalchemy import Column, Integer, String, Float

from app.database.connection import Base


class Investment(Base):

    __tablename__ = "investments"

    id = Column(Integer, primary_key=True, index=True)

    user_name = Column(String)

    amount = Column(Float)

    months = Column(Integer)

    estimated_return = Column(Float)

    final_amount = Column(Float)