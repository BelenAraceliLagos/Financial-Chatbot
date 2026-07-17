from reportlab.pdfgen import canvas
import os

CONTRACTS_DIR = "contracts"

os.makedirs(CONTRACTS_DIR, exist_ok=True)


def generate_contract_pdf(credit):

    file_path = (
        f"{CONTRACTS_DIR}/contract_{credit.id}.pdf"
    )

    pdf = canvas.Canvas(file_path)

    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        100,
        800,
        "Contrato Financiero"
    )

    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        100,
        740,
        f"Cliente: {credit.user_name}"
    )

    pdf.drawString(
        100,
        710,
        f"Monto: ${credit.amount}"
    )

    pdf.drawString(
        100,
        680,
        f"Meses: {credit.months}"
    )

    pdf.drawString(
        100,
        650,
        f"Estado: {credit.status}"
    )

    pdf.drawString(
        100,
        620,
        "Firma:"
    )

    pdf.line(150, 620, 320, 620)

    pdf.save()

    return file_path