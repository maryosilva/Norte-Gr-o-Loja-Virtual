from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / 'data' / 'loja.sqlite3'
ASSETS = ROOT / 'assets'
APP_NAME = 'Norte & Grão'
CATEGORIES = ('Cafés', 'Acessórios', 'Kits')
PAYMENTS = ('Pix', 'Cartão de crédito', 'Dinheiro')
SHIPPING_CENTS = 1500
FREE_SHIPPING_CENTS = 15000
