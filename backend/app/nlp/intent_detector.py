def detect_intent(message: str):

    message = message.lower()

    if any(word in message for word in [
        "credito",
        "préstamo",
        "prestamo",
        "dinero",
        "financiamiento"
    ]):

        return "credit"


    if any(word in message for word in [
        "invertir",
        "inversión",
        "inversion",
        "rentabilidad",
        "ganancia"
    ]):

        return "investment"


    if any(word in message for word in [
        "seguro",
        "protección",
        "proteger",
        "auto",
        "salud"
    ]):

        return "insurance"


    return "general"