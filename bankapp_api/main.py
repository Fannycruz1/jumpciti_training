from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from models import Customer, Account, TransactionRequest, LoginRequest, CustomerPublic
from service import (
    CustomerService,
    CustomerNotFoundError,
    AccountService,
    AccountNotFoundError,
    InvalidCredentialsError,
)

app = FastAPI(title="BankApp")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
customer_service = CustomerService()
account_service = AccountService()


@app.post("/api/v1/login", response_model=CustomerPublic)
def login(credentials: LoginRequest):
    try:
        return customer_service.authenticate(credentials.username, credentials.password)
    except InvalidCredentialsError:
        raise HTTPException(status_code=401, detail="Invalid username or password")


# --- Admin: customer management ---

@app.get("/api/v1/customers")
def get_customers():
    return customer_service.get_all()


@app.get("/api/v1/customers/{customer_id}")
def get_customer(customer_id: str):
    try:
        return customer_service.get_by_id(customer_id)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")


@app.post("/api/v1/customers", status_code=201)
def create_customer(customer: Customer):
    return customer_service.create(customer)


@app.put("/api/v1/customers/{customer_id}")
def update_customer(customer_id: str, customer: Customer):
    try:
        return customer_service.update(customer_id, customer)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")


@app.delete("/api/v1/customers/{customer_id}", status_code=204)
def delete_customer(customer_id: str):
    try:
        customer_service.delete(customer_id)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")
    return Response(status_code=204)


# --- Accounts ---

@app.get("/api/v1/accounts")
def get_accounts():
    return account_service.get_all()


@app.get("/api/v1/accounts/{account_id}")
def get_account(account_id: str):
    try:
        return account_service.get_by_id(account_id)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")


@app.post("/api/v1/accounts", status_code=201)
def create_account(account: Account):
    return account_service.create(account)


@app.delete("/api/v1/accounts/{account_id}", status_code=204)
def delete_account(account_id: str):
    try:
        account_service.delete(account_id)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    return Response(status_code=204)


@app.post("/api/v1/accounts/{account_id}/deposit")
def deposit(account_id: str, transaction: TransactionRequest):
    try:
        return account_service.deposit(account_id, transaction.amount)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/accounts/{account_id}/withdraw")
def withdraw(account_id: str, transaction: TransactionRequest):
    try:
        return account_service.withdraw(account_id, transaction.amount)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
