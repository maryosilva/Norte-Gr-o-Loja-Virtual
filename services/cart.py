from config import SHIPPING_CENTS, FREE_SHIPPING_CENTS

class CartService:
    def __init__(self, catalog):
        self.catalog = catalog
        self.quantities = {}

    def set_quantity(self, product_id, quantity):
        if type(quantity) is not int or quantity < 0:
            raise ValueError('Quantidade inválida.')
        if quantity == 0:
            self.quantities.pop(product_id, None)
            return
        product = self.catalog.get(product_id)
        if not product or not product.active or quantity > product.stock:
            raise ValueError('Quantidade indisponível no estoque.')
        self.quantities[product_id] = quantity

    def add(self, product_id):
        self.set_quantity(product_id, self.quantities.get(product_id, 0) + 1)

    def lines(self):
        return [(self.catalog.get(pid), qty) for pid, qty in self.quantities.items()]

    @staticmethod
    def shipping(subtotal):
        return SHIPPING_CENTS if 0 < subtotal < FREE_SHIPPING_CENTS else 0

    def totals(self):
        subtotal = sum(p.price_cents * qty for p, qty in self.lines() if p)
        shipping = self.shipping(subtotal)
        return subtotal, shipping, subtotal + shipping

    def count(self):
        return sum(self.quantities.values())

    def clear(self):
        self.quantities.clear()
