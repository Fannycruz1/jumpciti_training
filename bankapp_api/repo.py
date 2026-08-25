from models import Customer


class CustomerRepo:
    def __init__(self):
        self._customers = [
            Customer(id=1, name="Rohit", username="rohit", branch_id="BR1"),
            Customer(id=2, name="Mohit", username="mohit", branch_id="BR1"),
            Customer(id=3, name="Shobhit", username="shobhit", branch_id="BR2"),
            Customer(id=4, name="Amit", username="amit", branch_id="BR2"),
        ]

    def get_all(self):
        return self._customers

    def get_by_id(self, customer_id):
        for customer in self._customers:
            if customer.id == customer_id:
                return customer
        return None

    def create(self, customer):
        self._customers.append(customer)
        return customer

    def update(self, customer_id, customer):
        for index, existing in enumerate(self._customers):
            if existing.id == customer_id:
                self._customers[index] = customer
                return customer
        return None

    def delete(self, customer_id):
        customer = self.get_by_id(customer_id)
        if customer is None:
            return False
        self._customers.remove(customer)
        return True
