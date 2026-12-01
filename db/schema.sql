CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL,
 category TEXT NOT NULL,
 description TEXT NOT NULL,
 price_cents INTEGER NOT NULL CHECK(price_cents > 0),
 stock INTEGER NOT NULL CHECK(stock >= 0),
 image TEXT NOT NULL DEFAULT '',
 active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0, 1))
);
CREATE TABLE IF NOT EXISTS orders (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 customer TEXT NOT NULL,
 contact TEXT NOT NULL,
 address TEXT NOT NULL,
 payment TEXT NOT NULL,
 subtotal_cents INTEGER NOT NULL CHECK(subtotal_cents >= 0),
 shipping_cents INTEGER NOT NULL CHECK(shipping_cents >= 0),
 total_cents INTEGER NOT NULL CHECK(total_cents = subtotal_cents + shipping_cents),
 status TEXT NOT NULL DEFAULT 'Recebido' CHECK(status IN ('Recebido','Em preparo','Enviado','Entregue','Cancelado')),
 created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS order_items (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 order_id INTEGER NOT NULL REFERENCES orders(id),
 product_id INTEGER NOT NULL REFERENCES products(id),
 product_name TEXT NOT NULL,
 unit_price_cents INTEGER NOT NULL CHECK(unit_price_cents > 0),
 quantity INTEGER NOT NULL CHECK(quantity > 0)
);
CREATE INDEX IF NOT EXISTS idx_items_order ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category, active);
CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
