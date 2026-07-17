from pydantic import BaseModel


class InvestmentRequest(BaseModel):

    user_name: str

    amount: float

    months: int