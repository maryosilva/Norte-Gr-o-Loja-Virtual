from config import CATEGORIES
from models.product import Product

class CatalogService:
    def __init__(self, db):
        self.db = db

    def list(self, search='', category='', include_inactive=False, sort='name'):
        with self.db.connection() as conn:
            rows = conn.execute('SELECT * FROM products ORDER BY name').fetchall()
        term = search.strip().casefold()
        products = [Product(**dict(r)) for r in rows if (include_inactive or r['active']) and (not category or r['category'] == category) and (not term or term in (r['name']+' '+r['description']).casefold())]
        if sort == 'price_asc':
            products.sort(key=lambda p: p.price_cents)
        elif sort == 'price_desc':
            products.sort(key=lambda p: p.price_cents, reverse=True)
        return products

    def get(self, product_id):
        with self.db.connection() as conn:
            row = conn.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone()
        return Product(**dict(row)) if row else None

    def save(self, name, category, description, price_cents, stock, product_id=None):
        name, description = name.strip(), description.strip()
        if not 2 <= len(name) <= 80 or not 3 <= len(description) <= 400:
            raise ValueError('Informe nome (2 a 80 caracteres) e descrição (3 a 400).')
        if category not in CATEGORIES:
            raise ValueError('Selecione uma categoria válida.')
        if type(price_cents) is not int or not 1 <= price_cents <= 10000000 or type(stock) is not int or not 0 <= stock <= 100000:
            raise ValueError('Preço ou estoque inválido.')
        with self.db.connection(write=True) as conn:
            values = (name, category, description, price_cents, stock)
            if product_id is None:
                return conn.execute('INSERT INTO products(name,category,description,price_cents,stock) VALUES(?,?,?,?,?)', values).lastrowid
            if not conn.execute('UPDATE products SET name=?,category=?,description=?,price_cents=?,stock=? WHERE id=?', (*values, product_id)).rowcount:
                raise ValueError('Produto não encontrado.')
            return product_id

    def set_active(self, product_id, active):
        with self.db.connection(write=True) as conn:
            if not conn.execute('UPDATE products SET active=? WHERE id=?', (int(bool(active)), product_id)).rowcount:
                raise ValueError('Produto não encontrado.')
