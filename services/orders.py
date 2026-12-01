from config import PAYMENTS
from services.cart import CartService

TRANSITIONS = {'Recebido': ('Em preparo', 'Cancelado'), 'Em preparo': ('Enviado', 'Cancelado'), 'Enviado': ('Entregue',), 'Entregue': (), 'Cancelado': ()}

class OrderService:
    def __init__(self, db):
        self.db = db

    def checkout(self, quantities, customer, contact, address, payment, expected_total=None):
        customer, contact, address = customer.strip(), contact.strip(), address.strip()
        if not 2 <= len(customer) <= 100 or not 5 <= len(contact) <= 100 or not 8 <= len(address) <= 300:
            raise ValueError('Preencha nome, contato e endereço de entrega completos.')
        if payment not in PAYMENTS or not quantities:
            raise ValueError('Selecione o pagamento e adicione produtos ao carrinho.')
        with self.db.connection(write=True) as conn:
            items = []
            for pid, qty in dict(quantities).items():
                p = conn.execute('SELECT * FROM products WHERE id=? AND active=1', (pid,)).fetchone()
                if type(qty) is not int or qty < 1 or not p or p['stock'] < qty:
                    raise ValueError('Estoque alterado. Revise os itens do carrinho.')
                items.append((p, qty))
            subtotal = sum(p['price_cents'] * q for p, q in items)
            shipping = CartService.shipping(subtotal)
            if expected_total is not None and subtotal + shipping != expected_total:
                raise ValueError("Os valores mudaram. Volte ao carrinho e confira o novo total.")
            order_id = conn.execute('INSERT INTO orders(customer,contact,address,payment,subtotal_cents,shipping_cents,total_cents) VALUES(?,?,?,?,?,?,?)', (customer, contact, address, payment, subtotal, shipping, subtotal+shipping)).lastrowid
            for p, qty in items:
                conn.execute('INSERT INTO order_items(order_id,product_id,product_name,unit_price_cents,quantity) VALUES(?,?,?,?,?)', (order_id, p['id'], p['name'], p['price_cents'], qty))
                conn.execute('UPDATE products SET stock=stock-? WHERE id=?', (qty, p['id']))
            return order_id

    def list(self):
        with self.db.connection() as conn:
            return [dict(r) for r in conn.execute('SELECT * FROM orders ORDER BY id DESC')]

    def items(self, order_id):
        with self.db.connection() as conn:
            return [dict(r) for r in conn.execute('SELECT * FROM order_items WHERE order_id=? ORDER BY id', (order_id,))]

    def change_status(self, order_id, status):
        with self.db.connection(write=True) as conn:
            order = conn.execute('SELECT status FROM orders WHERE id=?', (order_id,)).fetchone()
            if not order or status not in TRANSITIONS[order['status']]:
                raise ValueError('Esta mudança de status não é permitida.')
            if status == 'Cancelado':
                for item in conn.execute('SELECT product_id,quantity FROM order_items WHERE order_id=?', (order_id,)).fetchall():
                    conn.execute('UPDATE products SET stock=stock+? WHERE id=?', (item['quantity'], item['product_id']))
            conn.execute('UPDATE orders SET status=? WHERE id=?', (status, order_id))

    def metrics(self):
        with self.db.connection() as conn:
            orders = conn.execute("SELECT COUNT(*) AS count, COALESCE(SUM(total_cents),0) AS total FROM orders WHERE status != 'Cancelado'").fetchone()
            pending = conn.execute("SELECT COUNT(*) FROM orders WHERE status IN ('Recebido','Em preparo')").fetchone()[0]
            low = conn.execute('SELECT COUNT(*) FROM products WHERE active=1 AND stock<=5').fetchone()[0]
            return dict(count=orders['count'], total=orders['total'], pending=pending, low=low)
