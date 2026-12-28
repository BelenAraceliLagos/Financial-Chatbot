from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.models.investment_model import Investment
from app.schemas.investment_schema import InvestmentRequest


router = APIRouter(
    prefix="/investments",
    tags=["Investments"]
)


def get_db():

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post("/simulate")
def simulate_investment(
    request: InvestmentRequest,
    db: Session = Depends(get_db)
):

    annual_return = 0.12

    monthly_return = annual_return / 12

    profit = (
        request.amount *
        monthly_return *
        request.months
    )

    final_amount = (
        request.amount + profit
    )

    investment = Investment(
        user_name=request.user_name,
        amount=request.amount,
        months=request.months,
        estimated_return=round(profit, 2),
        final_amount=round(final_amount, 2)
    )

    db.add(investment)

    db.commit()

    db.refresh(investment)

    return {
        "investment_id": investment.id,
        "estimated_profit": round(profit, 2),
        "final_amount": round(final_amount, 2)
    }


@router.get("/")
def get_investments(
    db: Session = Depends(get_db)
):

    investments = db.query(Investment).all()

    return investments