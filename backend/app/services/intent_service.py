def detect_intent(message: str):

    message = message.lower()

    # CREDITOS

    credit_keywords = [
        "credito",
        "préstamo",
        "prestamo",
        "dinero",
        "financiamiento",
        "cuotas"
    ]

    # INVERSIONES

    investment_keywords = [
        "invertir",
        "inversión",
        "inversion",
        "rentabilidad",
        "acciones",
        "fondos",
        "ahorro"
    ]

    # SEGUROS

    insurance_keywords = [
        "seguro",
        "protección",
        "proteccion",
        "vida",
        "automovil",
        "salud"
    ]

    if any(word in message for word in credit_keywords):
        return "credit"

    if any(word in message for word in investment_keywords):
        return "investment"

    if any(word in message for word in insurance_keywords):
        return "insurance"

    return "general"