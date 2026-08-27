from pydantic import BaseModel


class Customer(BaseModel):
    id: str | None = None
    name: str
    username: str
    password: str
    role: str


class Account(BaseModel):
    id: str | None = None
    username: str
    accounttype: str
    balance: float
    branch_id: str


class TransactionRequest(BaseModel):
    amount: float


class LoginRequest(BaseModel):
    username: str
    password: str


class CustomerPublic(BaseModel):
    id: str | None = None
    name: str
    username: str
    role: str
