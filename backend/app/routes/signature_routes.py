from fastapi import APIRouter, Depends, HTTPException
import base64
import os

from sqlalchemy.orm import Session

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

router = APIRouter(
    prefix="/signature",
    tags=["Signature"]
)


def get_db():

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post("/sign/{credit_id}")
def sign_contract(
    credit_id: int,
    request: SignatureRequest,
    db: Session = Depends(get_db)
):

    credit = db.query(Credit).filter(
        Credit.id == credit_id
    ).first()

    if not credit:

        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    if credit.status == "Rechazado":

        raise HTTPException(
            status_code=400,
            detail="No se puede firmar un crédito rechazado"
        )

    # GUARDAR FIRMA

    credit.signed = "Yes"
    credit.signed_by = credit.user_name

    db.commit()

    if not os.path.exists("contracts"):
        os.makedirs("contracts")

    signature_data = request.signature.split(",")[1]

    signature_path = (
        f"contracts/signature_{credit.id}.png"
    )

    with open(signature_path, "wb") as f:

        f.write(base64.b64decode(signature_data))

    # PDF

    pdf_path = f"contracts/contract_{credit.id}.pdf"

    doc = SimpleDocTemplate(
        pdf_path,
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
        <b>{credit.user_name}</b>
        </font>
        """,
        styles["BodyText"]
    )

    elements.append(signature)

    elements.append(Spacer(1, 20))

    signature_image = Image(
        signature_path,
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

    return {
        "message": "Contrato firmado correctamente",
        "contract_url":
            f"http://localhost:8000/contracts/contract_{credit.id}.pdf"
    }