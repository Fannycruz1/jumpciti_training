from pydantic import BaseModel


class Customer(BaseModel):
    id: int
    name: str
    username: str
    branch_id: str
