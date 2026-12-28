from fastapi import APIRouter, Depends, HTTPException
import base64
import binascii
from pathlib import Path
from xml.sax.saxutils import escape

from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from fastapi.responses import FileResponse

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    Image
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

from app.schemas.signature_schema import SignatureRequest
from app.database.connection import SessionLocal
from app.models.credit_model import Credit
from app.models.user import User
from app.utils.jwt_handler import ALGORITHM, SECRET_KEY

router = APIRouter(
    prefix="/signature",
    tags=["Signature"]
)

security = HTTPBearer()
CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"


def get_db():

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Token inválido") from exc

    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first() if email else None
    if user is None:
        raise HTTPException(status_code=401, detail="Usuario no autenticado")
    return user


@router.post("/sign/{credit_id}")
def sign_contract(
    credit_id: int,
    request: SignatureRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    credit = db.query(Credit).filter(
        Credit.id == credit_id
    ).first()

    if not credit:

        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    if credit.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    if credit.status == "Rechazado":

        raise HTTPException(
            status_code=400,
            detail="No se puede firmar un crédito rechazado"
        )

    if credit.signed == "Yes":
        raise HTTPException(status_code=400, detail="El contrato ya fue firmado")

    try:
        signature_data = request.signature.split(",", 1)[1]
        signature_bytes = base64.b64decode(signature_data, validate=True)
    except (IndexError, binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Firma inválida") from exc

    if not request.signature.startswith("data:image/png;base64,"):
        raise HTTPException(status_code=422, detail="La firma debe ser una imagen PNG")

    CONTRACTS_DIR.mkdir(parents=True, exist_ok=True)
    signature_path = CONTRACTS_DIR / f"signature_{credit.id}.png"

    with signature_path.open("wb") as f:

        f.write(signature_bytes)

    # PDF

    pdf_path = CONTRACTS_DIR / f"contract_{credit.id}.pdf"

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    elements = []

    # =========================================
    # IDENTIFICAR PRODUCTO
    # =========================================

    product_title = "CONTRATO FINANCIERO"

    intro_text = ""

    table_data = []

    terms_text = ""

    # =========================================
    # CREDITOS
    # =========================================

    if (
        credit.status == "Aprobado"
        or credit.status == "Rechazado"
    ):

        product_title = "CONTRATO DE CRÉDITO"

        intro_text = """
        El presente contrato certifica la aprobación
        de un crédito financiero solicitado por el cliente.
        """

        table_data = [
            ["Campo", "Información"],
            ["Cliente", credit.user_name],
            ["Monto", f"${credit.amount}"],
            ["Cuotas", str(credit.months)],
            ["Salario", f"${credit.salary}"],
            ["Estado", credit.status],
            ["Firmado por", credit.user_name]
        ]

        terms_text = """
        El cliente se compromete a cumplir
        las obligaciones de pago establecidas
        en este contrato financiero.
        """

    # =========================================
    # INVERSIONES
    # =========================================

    elif "Inversión" in credit.status:

        product_title = "CONTRATO DE INVERSIÓN"

        intro_text = """
        El presente documento certifica
        la apertura de una inversión financiera.
        """

        table_data = [
            ["Campo", "Información"],
            ["Inversionista", credit.user_name],
            ["Monto invertido", f"${credit.amount}"],
            ["Duración", "12 meses"],
            ["Estado", credit.status],
            ["Firmado por", credit.user_name]
        ]

        terms_text = """
        La rentabilidad puede variar según
        el comportamiento del mercado financiero.
        """

    # =========================================
    # SEGUROS
    # =========================================

    elif "Seguro" in credit.status:

        product_title = "CONTRATO DE SEGURO"

        intro_text = """
        El presente contrato certifica
        la contratación de un seguro financiero.
        """

        table_data = [
            ["Campo", "Información"],
            ["Cliente", credit.user_name],
            ["Producto", credit.status],
            ["Vigencia", "12 meses"],
            ["Estado", "Activo"],
            ["Firmado por", credit.user_name]
        ]

        terms_text = """
        El cliente acepta las condiciones
        generales y coberturas del seguro contratado.
        """

    # =========================================
    # TITLE
    # =========================================

    title = Paragraph(
        f"<b>{product_title}</b>",
        styles["Title"]
    )

    elements.append(title)

    elements.append(Spacer(1, 20))

    # INTRO

    intro = Paragraph(
        intro_text,
        styles["BodyText"]
    )

    elements.append(intro)

    elements.append(Spacer(1, 20))

    # TABLA

    table = Table(
        table_data,
        colWidths=[180, 280]
    )

    table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("GRID", (0, 0), (-1, -1), 1, colors.black),

        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),

        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),

        ("FONTSIZE", (0, 0), (-1, -1), 11),
    ]))

    elements.append(table)

    elements.append(Spacer(1, 30))

    # TERMINOS

    terms_title = Paragraph(
        "<b>Términos y Condiciones</b>",
        styles["Heading2"]
    )

    elements.append(terms_title)

    elements.append(Spacer(1, 10))

    terms = Paragraph(
        terms_text,
        styles["BodyText"]
    )

    elements.append(terms)

    elements.append(Spacer(1, 30))

    # FIRMA

    elements.append(HRFlowable(width="100%"))

    elements.append(Spacer(1, 20))

    signature = Paragraph(
        f"""
        <b>Firma Digital</b><br/><br/>

        Firmado electrónicamente por:<br/><br/>

        <font size="14">
        <b>{escape(credit.user_name)}</b>
        </font>
        """,
        styles["BodyText"]
    )

    elements.append(signature)

    elements.append(Spacer(1, 20))

    signature_image = Image(
        str(signature_path),
        width=2.5 * inch,
        height=1 * inch
    )

    elements.append(signature_image)

    elements.append(Spacer(1, 30))

    # FOOTER

    footer = Paragraph(
        """
        Documento generado automáticamente por FinTec Mayor.
        Este contrato posee validez digital.
        """,
        styles["Italic"]
    )

    elements.append(footer)

    # BUILD PDF

    doc.build(elements)

    credit.signed = "Yes"
    credit.signed_by = credit.user_name
    db.commit()

    return {
        "message": "Contrato firmado correctamente",
        "contract_url": f"/signature/contract/{credit.id}"
    }


@router.get("/contract/{credit_id}")
def download_contract(
    credit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    credit = db.query(Credit).filter(Credit.id == credit_id).first()
    if credit is None or credit.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Contrato no encontrado")

    contract_path = CONTRACTS_DIR / f"contract_{credit_id}.pdf"
    if not contract_path.is_file():
        raise HTTPException(status_code=404, detail="Contrato no encontrado")

    return FileResponse(
        contract_path,
        media_type="application/pdf",
        filename=f"contrato_{credit_id}.pdf",
    )