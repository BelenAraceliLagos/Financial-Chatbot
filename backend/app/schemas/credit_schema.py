from pydantic import BaseModel


class CreditRequest(BaseModel):

    user_name: str

    amount: float

    months: int

    salary: float