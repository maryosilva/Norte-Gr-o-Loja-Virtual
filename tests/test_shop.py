import tempfile
import unittest
from pathlib import Path
from db.database import Database
from services.catalog import CatalogService
from services.cart import CartService
from services.orders import OrderService
from utils.formatting import money, parse_price

class ShopTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Database(Path(self.tmp.name) / 'test.sqlite3')
        self.db.initialize()
        self.catalog = CatalogService(self.db)
        self.cart = CartService(self.catalog)
        self.orders = OrderService(self.db)
        self.p = self.catalog.list()[0]

    def buy(self, quantities=None, **kwargs):
        return self.orders.checkout(quantities if quantities is not None else {self.p.id: 2}, 'Cliente Teste', '999999999', 'Rua Teste, 123', 'Pix', **kwargs)

    def test_seed_idempotent_and_persistence(self):
        self.assertEqual(len(self.catalog.list()), 8)
        self.db.initialize()
        self.assertEqual(len(self.catalog.list()), 8)
        other = Database(self.db.path)
        self.assertEqual(len(CatalogService(other).list()), 8)

    def test_catalog_filter_and_sort(self):
        self.assertTrue(all(p.category == 'Kits' for p in self.catalog.list(category='Kits')))
        self.assertEqual(len(self.catalog.list(search='aurora')), 1)
        prices = [p.price_cents for p in self.catalog.list(sort='price_asc')]
        self.assertEqual(prices, sorted(prices))

    def test_product_crud(self):
        pid = self.catalog.save('Café teste', 'Cafés', 'Descrição válida', 1000, 3)
        self.catalog.save('Café editado', 'Cafés', 'Descrição alterada', 1500, 4, pid)
        self.assertEqual(self.catalog.get(pid).price_cents, 1500)
        self.catalog.set_active(pid, False)
        self.assertNotIn(pid, [p.id for p in self.catalog.list()])
        self.catalog.set_active(pid, True)
        self.assertIn(pid, [p.id for p in self.catalog.list()])

    def test_validation(self):
        for args in [('x','Cafés','ok',100,1),('Café','Outra','válido',100,1),('Café','Cafés','válido',-100,1),('Café','Cafés','válido',100,-1)]:
            with self.assertRaises(ValueError):
                self.catalog.save(*args)

    def test_cart_quantity_and_shipping(self):
        self.cart.add(self.p.id)
        self.assertEqual(self.cart.count(), 1)
        self.assertEqual(self.cart.totals()[2], self.p.price_cents + 1500)
        self.assertEqual(CartService.shipping(15000), 0)
        self.assertEqual(CartService.shipping(14999), 1500)
        with self.assertRaises(ValueError):
            self.cart.set_quantity(self.p.id, self.p.stock + 1)
        self.cart.set_quantity(self.p.id, 0)
        self.assertEqual(self.cart.totals(), (0,0,0))

    def test_checkout_reduces_stock_and_preserves_item_price(self):
        oid = self.buy()
        self.assertEqual(self.catalog.get(self.p.id).stock, self.p.stock - 2)
        order = OrderService(Database(self.db.path)).list()[0]
        self.assertEqual(order['id'], oid)
        self.assertEqual(order['subtotal_cents'], 2*self.p.price_cents)
        self.catalog.save(self.p.name, self.p.category, self.p.description, 9999, 3, self.p.id)
        self.assertEqual(self.orders.items(oid)[0]['unit_price_cents'], self.p.price_cents)

    def test_invalid_checkout_rolls_back_all_items(self):
        other = self.catalog.list()[1]
        with self.assertRaises(ValueError):
            self.buy({self.p.id: 1, other.id: other.stock + 1})
        self.assertEqual(self.catalog.get(self.p.id).stock, self.p.stock)
        self.assertEqual(self.orders.list(), [])

    def test_inactive_product_rejected(self):
        self.cart.add(self.p.id)
        self.catalog.set_active(self.p.id, False)
        with self.assertRaises(ValueError):
            self.buy(self.cart.quantities)
        self.assertFalse(self.orders.list())

    def test_price_change_rejected(self):
        with self.assertRaises(ValueError):
            self.buy(expected_total=1)
        self.assertFalse(self.orders.list())
        self.assertEqual(self.catalog.get(self.p.id).stock, self.p.stock)

    def test_cancel_restocks_only_once(self):
        oid = self.buy()
        self.orders.change_status(oid, 'Em preparo')
        self.orders.change_status(oid, 'Cancelado')
        self.assertEqual(self.catalog.get(self.p.id).stock, self.p.stock)
        with self.assertRaises(ValueError):
            self.orders.change_status(oid, 'Cancelado')
        self.assertEqual(self.orders.metrics()['count'], 0)

    def test_fulfillment(self):
        oid = self.buy()
        for status in ('Em preparo','Enviado','Entregue'):
            self.orders.change_status(oid, status)
        self.assertEqual(self.orders.list()[0]['status'], 'Entregue')
        with self.assertRaises(ValueError):
            self.orders.change_status(oid, 'Cancelado')

    def test_money(self):
        self.assertEqual(parse_price('1.234,56'), 123456)
        self.assertEqual(money(123456), 'R$ 1.234,56')
        for value in ('0','-1','NaN','Infinity','1,234','abc'):
            with self.assertRaises(ValueError):
                parse_price(value)

if __name__ == '__main__':
    unittest.main()
