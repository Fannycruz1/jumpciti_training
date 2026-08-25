from repo import CustomerRepo


class CustomerNotFoundError(Exception):
    pass


class CustomerService:
    def __init__(self):
        self._repo = CustomerRepo()

    def get_all(self):
        return self._repo.get_all()

    def get_by_id(self, customer_id):
        customer = self._repo.get_by_id(customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {customer_id} not found")
        return customer

    def create(self, customer):
        return self._repo.create(customer)

    def update(self, customer_id, customer):
        self.get_by_id(customer_id)
        return self._repo.update(customer_id, customer)

    def delete(self, customer_id):
        self.get_by_id(customer_id)
        self._repo.delete(customer_id)
