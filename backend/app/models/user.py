from sqlalchemy import Column, Integer, String
import uuid

from app.database.connection import Base

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String)

    email = Column(String, unique=True)

    password = Column(String)

    password = Column(String)