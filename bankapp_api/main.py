import os

from fastapi import FastAPI, HTTPException, Response, Depends, Cookie, Query, status
from fastapi.middleware.cors import CORSMiddleware

from auth import (
    create_access_token,
    decode_access_token,
    COOKIE_NAME,
    COOKIE_MAX_AGE,
    COOKIE_SECURE,
    COOKIE_SAMESITE,
)
from models import (
    Customer,
    Account,
    TransactionRequest,
    TransferRequest,
    LoginRequest,
    CustomerPublic,
)
from service import (
    CustomerService,
    CustomerNotFoundError,
    AccountService,
    AccountNotFoundError,
    InvalidCredentialsError,
    SameAccountTransferError,
)

app = FastAPI(title="BankApp")
allowed_origins = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    # The session cookie only travels cross-origin when credentials are allowed,
    # which in turn requires an explicit origin list rather than "*".
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
customer_service = CustomerService()
account_service = AccountService()

# --- Auth dependencies ---

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
)


def get_current_customer(access_token: str | None = Cookie(default=None)) -> CustomerPublic:
    """Resolve the caller from the session cookie, or 401.

    The cookie is httpOnly, so the browser attaches it automatically and no
    frontend code ever touches the token.
    """
    if not access_token:
        raise _UNAUTHORIZED
    claims = decode_access_token(access_token)
    if claims is None:
        raise _UNAUTHORIZED
    customer = customer_service.get_by_username(claims["sub"])
    if customer is None:
        raise _UNAUTHORIZED
    return CustomerPublic(**customer.model_dump(exclude={"password"}))


def require_admin(
    current: CustomerPublic = Depends(get_current_customer),
) -> CustomerPublic:
    """Allow only admins through."""
    if current.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return current


def _require_owner_or_admin(current: CustomerPublic, owner_username: str) -> None:
    if current.role != "admin" and current.username != owner_username:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your account")


# --- Public ---

@app.get("/api/v1/health")
def health():
    from db import client
    client.admin.command("ping")
    return {"ok": True}


@app.post("/api/v1/login", response_model=CustomerPublic)
def login(credentials: LoginRequest, response: Response):
    try:
        customer = customer_service.authenticate(credentials.username, credentials.password)
    except InvalidCredentialsError:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    # The token goes out only as an httpOnly cookie — never in the response
    # body — so page scripts (and any XSS on the page) cannot read it.
    response.set_cookie(
        key=COOKIE_NAME,
        value=create_access_token(customer.username, customer.role),
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/",
    )
    return CustomerPublic(**customer.model_dump(exclude={"password"}))


@app.post("/api/v1/logout", status_code=204)
def logout():
    # Built here rather than taking the injected Response, because a returned
    # Response replaces the injected one and would drop the Set-Cookie header.
    response = Response(status_code=204)
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        path="/",
    )
    return response


@app.get("/api/v1/me", response_model=CustomerPublic)
def read_me(current: CustomerPublic = Depends(get_current_customer)):
    return current


# --- Admin: customer management ---

@app.get("/api/v1/customers", response_model=list[CustomerPublic])
def get_customers(_: CustomerPublic = Depends(require_admin)):
    return customer_service.get_all()


@app.get("/api/v1/customers/{customer_id}", response_model=CustomerPublic)
def get_customer(customer_id: str, _: CustomerPublic = Depends(require_admin)):
    try:
        return customer_service.get_by_id(customer_id)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")


@app.post("/api/v1/customers", status_code=201)
def create_customer(customer: Customer, _: CustomerPublic = Depends(require_admin)):
    return customer_service.create(customer)


@app.put("/api/v1/customers/{customer_id}")
def update_customer(
    customer_id: str, customer: Customer, _: CustomerPublic = Depends(require_admin)
):
    try:
        return customer_service.update(customer_id, customer)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")


@app.delete("/api/v1/customers/{customer_id}", status_code=204)
def delete_customer(customer_id: str, _: CustomerPublic = Depends(require_admin)):
    try:
        customer_service.delete(customer_id)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")
    return Response(status_code=204)


# --- Accounts ---

@app.get("/api/v1/accounts")
def get_accounts(_: CustomerPublic = Depends(require_admin)):
    return account_service.get_all()


@app.get("/api/v1/accounts/me")
def get_my_accounts(current: CustomerPublic = Depends(get_current_customer)):
    return account_service.get_by_username(current.username)


@app.get("/api/v1/accounts/{account_id}")
def get_account(account_id: str, current: CustomerPublic = Depends(get_current_customer)):
    try:
        account = account_service.get_by_id(account_id)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    _require_owner_or_admin(current, account.username)
    return account


@app.post("/api/v1/accounts", status_code=201)
def create_account(account: Account, _: CustomerPublic = Depends(require_admin)):
    return account_service.create(account)


@app.delete("/api/v1/accounts/{account_id}", status_code=204)
def delete_account(account_id: str, _: CustomerPublic = Depends(require_admin)):
    try:
        account_service.delete(account_id)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    return Response(status_code=204)


@app.post("/api/v1/accounts/{account_id}/deposit")
def deposit(
    account_id: str,
    transaction: TransactionRequest,
    current: CustomerPublic = Depends(get_current_customer),
):
    try:
        account = account_service.get_by_id(account_id)
        _require_owner_or_admin(current, account.username)
        return account_service.deposit(account_id, transaction.amount_cents)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/accounts/{account_id}/withdraw")
def withdraw(
    account_id: str,
    transaction: TransactionRequest,
    current: CustomerPublic = Depends(get_current_customer),
):
    try:
        account = account_service.get_by_id(account_id)
        _require_owner_or_admin(current, account.username)
        return account_service.withdraw(account_id, transaction.amount_cents)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/accounts/{account_id}/transfer")
def transfer(
    account_id: str,
    transfer_request: TransferRequest,
    current: CustomerPublic = Depends(get_current_customer),
):
    try:
        from_account = account_service.get_by_id(account_id)
        to_account = account_service.get_by_id(transfer_request.to_account_id)
        _require_owner_or_admin(current, from_account.username)
        # Ownership is required on both sides, not just existence — this is
        # what keeps "transfer" from becoming a way to pay a stranger. If
        # cross-customer transfers are ever wanted, this second check is the
        # line to relax, and get_my_recipient-style name lookup would need
        # to be added alongside it.
        _require_owner_or_admin(current, to_account.username)
        updated_from, updated_to = account_service.transfer(
            account_id, transfer_request.to_account_id, transfer_request.amount_cents
        )
        return {"from_account": updated_from, "to_account": updated_to}
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
    except (SameAccountTransferError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/accounts/{account_id}/transactions")
def get_account_transactions(
    account_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    current: CustomerPublic = Depends(get_current_customer),
):
    try:
        account = account_service.get_by_id(account_id)
        _require_owner_or_admin(current, account.username)
        return account_service.get_transactions(account_id, limit)
    except AccountNotFoundError:
        raise HTTPException(status_code=404, detail="Account not found")
