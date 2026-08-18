from pydantic import BaseModel

class AccountCreate(BaseModel):
    phone: str
    session_name: str

class AccountResponse(BaseModel):
    id: int
    phone: str
    session_name: str
    status: str

    class Config:
        from_attributes = True

class SendRequest(BaseModel):
    session_name: str
    groups: list[str]
    message: str        