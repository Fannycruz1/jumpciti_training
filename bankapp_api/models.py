from pydantic import BaseModel


class Customer(BaseModel):
    id: str | None = None
    name: str
    username: str
    branch_id: str
