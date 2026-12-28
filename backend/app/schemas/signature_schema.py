from pydantic import BaseModel


class SignatureRequest(BaseModel):
    signer_name: str
    signature: str