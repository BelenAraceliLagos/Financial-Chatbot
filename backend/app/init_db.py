from app.database.connection import engine
from app.models.user import User
from app.models.credit_model import Credit
from app.models.investment_model import Investment

User.metadata.create_all(bind=engine)
Credit.metadata.create_all(bind=engine)
Investment.metadata.create_all(bind=engine)


print("Database initialized")