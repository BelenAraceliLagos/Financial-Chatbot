from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_ORIGIN
from app.routes.auth_routes import router as auth_router
from app.routes.chatbot_routes import router as chatbot_router
from app.routes.credit_routes import router as credit_router
from app.routes.signature_routes import router as signature_router
from app.routes.investment_routes import router as investment_router


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(chatbot_router)
app.include_router(credit_router)
app.include_router(signature_router)
app.include_router(investment_router)

@app.get("/")
def root():
    return {
        "message": "Financial Chatbot API"
    }