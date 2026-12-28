import math

from fastapi import APIRouter, Depends
from fastapi import HTTPException
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer
from jose import jwt

from app.models.user import User
from app.database.connection import SessionLocal
from app.schemas.chat_schema import ChatRequest
from app.models.credit_model import Credit
from app.services.intent_service import detect_intent

from app.utils.jwt_handler import ALGORITHM, SECRET_KEY

router = APIRouter(
    prefix="/chat",
    tags=["Chatbot"]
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
# CHAT SESSIONS
# =========================================

chat_sessions = {}


def parse_positive_amount(value: str, field: str) -> float:
    normalized = value.replace("$", "").replace(" ", "").replace(".", "").replace(",", ".")
    try:
        amount = float(normalized)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Ingresa {field} como un número.",
        ) from exc

    if not math.isfinite(amount) or amount <= 0:
        raise HTTPException(
            status_code=422,
            detail=f"{field.capitalize()} debe ser mayor que cero.",
        )
    return amount


# =========================================
# CHAT ENDPOINT
# =========================================

@router.post("/message")
def chatbot_message(
    request: ChatRequest,
    credentials=Depends(security),
    db: Session = Depends(get_db)
):

    # =====================================
    # AUTH
    # =====================================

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

    # =====================================
    # USER SESSION
    # =====================================

    user_id = str(user.id)

    if user_id not in chat_sessions:

        chat_sessions[user_id] = {
            "intent": None,
            "step": None,
            "data": {}
        }

    session = chat_sessions[user_id]

    message = request.message.strip()

    # =========================================
    # DETECTAR INTENCION
    # =========================================

    if session["intent"] is None:

        intent = detect_intent(message)

        # =====================================
        # CREDITOS
        # =====================================

        if intent == "credit":

            session["intent"] = "credit"
            session["step"] = "amount"

            session["data"]["user_name"] = user.full_name

            return {
                "response":
                    f"""
Perfecto {user.full_name}.

¿Qué monto deseas solicitar? Escríbelo en números.
                    """
            }

        # =====================================
        # INVERSIONES
        # =====================================

        if intent == "investment":

            session["intent"] = "investment"
            session["step"] = "amount"

            session["data"]["user_name"] = user.full_name

            return {
                "response":
                    f"""
Excelente {user.full_name}.

¿Cuánto deseas invertir? Escríbelo en números.
                    """
            }

        # =====================================
        # SEGUROS
        # =====================================

        if intent == "insurance":

            session["intent"] = "insurance"
            session["step"] = "insurance_type"

            session["data"]["user_name"] = user.full_name

            return {
                "response":
                    f"""
Perfecto {user.full_name}.

¿Qué tipo de seguro deseas?

• Vida
• Salud
• Automotriz
                    """
            }

        return {
            "response":
                """
Puedo ayudarte con:

• Créditos
• Inversiones
• Seguros

¿Qué producto financiero necesitas?
                """
        }

    # =========================================
    # FLUJO CREDITOS
    # =========================================

    if session["intent"] == "credit":

        # MONTO

        if session["step"] == "amount":

            session["data"]["amount"] = parse_positive_amount(message, "el monto")
            session["step"] = "months"

            return {
                "response":
                    "¿En cuántas cuotas?"
            }

        # CUOTAS

        if session["step"] == "months":

            try:
                months = int(message)
            except ValueError as exc:
                raise HTTPException(
                    status_code=422,
                    detail="Ingresa la cantidad de cuotas como un número entero.",
                ) from exc
            if months < 1 or months > 480:
                raise HTTPException(
                    status_code=422,
                    detail="La cantidad de cuotas debe estar entre 1 y 480.",
                )
            session["data"]["months"] = months
            session["step"] = "salary"

            return {
                "response":
                    "¿Cuál es tu salario mensual?"
            }

        # SALARIO

        if session["step"] == "salary":

            salary = parse_positive_amount(message, "el ingreso mensual")

            data = session["data"]

            status = "Aprobado"

            if salary < data["amount"] / 2:
                status = "Rechazado"

            credit = Credit(
                user_name=data["user_name"],
                amount=data["amount"],
                months=data["months"],
                salary=salary,
                status=status,
                user_id=user.id
            )

            db.add(credit)

            db.commit()

            db.refresh(credit)

            chat_sessions[user_id] = {
                "intent": None,
                "step": None,
                "data": {}
            }

            if status == "Rechazado":

                return {
                    "response":
                        """
Tu solicitud fue rechazada.

El salario ingresado no cumple
con las condiciones mínimas.
                        """
                }

            return {
                "response":
                    f"""
Tu crédito fue aprobado.

Monto:
${credit.amount}

Cuotas:
{credit.months}

Ahora puedes firmar tu contrato digital.
                    """,
                "credit_id": credit.id
            }

    # =========================================
    # FLUJO INVERSIONES
    # =========================================

    if session["intent"] == "investment":

        # MONTO

        if session["step"] == "amount":

            session["data"]["amount"] = parse_positive_amount(message, "el monto")
            session["step"] = "risk"

            return {
                "response":
                    """
¿Qué perfil de riesgo deseas?

• Bajo
• Medio
• Alto
                    """
            }

        # RIESGO

        if session["step"] == "risk":

            risk = message

            data = session["data"]

            investment = Credit(
                user_name=data["user_name"],
                amount=data["amount"],
                months=12,
                salary=0,
                status="Inversión Activa",
                user_id=user.id
            )

            db.add(investment)

            db.commit()

            db.refresh(investment)

            chat_sessions[user_id] = {
                "intent": None,
                "step": None,
                "data": {}
            }

            return {
                "response":
                    f"""
Tu inversión fue creada correctamente.

Monto:
${data["amount"]}

Perfil:
{risk}

Ahora puedes firmar tu contrato digital.
                    """,
                "credit_id": investment.id
            }

    # =========================================
    # FLUJO SEGUROS
    # =========================================

    if session["intent"] == "insurance":

        # TIPO SEGURO

        if session["step"] == "insurance_type":

            session["data"]["insurance_type"] = message.lower()
            session["step"] = "coverage"

            return {
                "response":
                    "¿Qué cobertura necesitas?"
            }

        # COBERTURA

        if session["step"] == "coverage":

            lower_message = message.lower()

            # =====================================
            # EL USUARIO PIDE INFORMACION
            # =====================================

            if (
                "opciones" in lower_message
                or "tipos" in lower_message
                or "cobertura" in lower_message
                or "que incluyen" in lower_message
                or "informacion" in lower_message
                or "que opciones hay" in lower_message
            ):

                insurance_type = session["data"]["insurance_type"]

                # VIDA

                if insurance_type == "vida":

                    return {
                        "response":
                            """
Coberturas disponibles para seguro de vida:

• Básica:
Cobertura por fallecimiento.

• Premium:
Incluye invalidez y enfermedades graves.

• Full:
Incluye asistencia médica y cobertura familiar.

¿Cuál deseas contratar?
                            """
                    }

                # SALUD

                if insurance_type == "salud":

                    return {
                        "response":
                            """
Coberturas disponibles para seguro de salud:

• Básica:
Consultas generales.

• Avanzada:
Especialistas y exámenes.

• Full:
Hospitalización y urgencias.

¿Cuál deseas contratar?
                            """
                    }

                # AUTOMOTRIZ

                return {
                    "response":
                        """
Coberturas disponibles para seguro automotriz:

• Básica:
Daños a terceros.

• Premium:
Robo y accidentes.

• Full:
Cobertura completa y asistencia.

¿Cuál deseas contratar?
                        """
                }

            # =====================================
            # EL USUARIO ELIGE COBERTURA
            # =====================================

            coverage = message

            data = session["data"]

            insurance = Credit(
                user_name=data["user_name"],
                amount=0,
                months=12,
                salary=0,
                status=f"Seguro {data['insurance_type']}",
                user_id=user.id
            )

            db.add(insurance)

            db.commit()

            db.refresh(insurance)

            chat_sessions[user_id] = {
                "intent": None,
                "step": None,
                "data": {}
            }

            return {
                "response":
                    f"""
Tu seguro fue generado correctamente.

Tipo:
{data["insurance_type"]}

Cobertura:
{coverage}

Ahora puedes firmar tu contrato digital.
                    """,
                "credit_id": insurance.id
            }

    # =========================================
    # FALLBACK
    # =========================================

    return {
        "response":
            "No logré entender tu solicitud."
    }