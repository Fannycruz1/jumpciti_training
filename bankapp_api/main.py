from fastapi import FastAPI, HTTPException, Response

from models import Customer
from service import CustomerService, CustomerNotFoundError

app = FastAPI(title="BankApp")
service = CustomerService()


@app.get("/api/v1/customers")
def get_customers():
    return service.get_all()


@app.get("/api/v1/customers/{customer_id}")
def get_customer(customer_id: str):
    try:
        return service.get_by_id(customer_id)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")


@app.post("/api/v1/customers", status_code=201)
def create_customer(customer: Customer):
    return service.create(customer)


@app.put("/api/v1/customers/{customer_id}")
def update_customer(customer_id: str, customer: Customer):
    try:
        return service.update(customer_id, customer)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")


@app.delete("/api/v1/customers/{customer_id}", status_code=204)
def delete_customer(customer_id: str):
    try:
        service.delete(customer_id)
    except CustomerNotFoundError:
        raise HTTPException(status_code=404, detail="Customer not found")
    return Response(status_code=204)
