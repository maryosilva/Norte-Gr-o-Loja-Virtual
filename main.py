import argparse
import flet as ft
from config import APP_NAME, ASSETS
from db.database import Database
from services.catalog import CatalogService
from services.cart import CartService
from services.orders import OrderService
from components.theme import *
from modules.store import StoreView
from modules.cart import CartView, CheckoutView
from modules.orders import OrdersView
from modules.admin import AdminView, ProductForm
from utils.formatting import money

class ShopApp:
    """Coordinates the local session; persistent business data lives in SQLite."""
    def __init__(self, page, db):
        self.page = page
        self.catalog = CatalogService(db)
        self.cart = CartService(self.catalog)
        self.orders = OrderService(db)
        self.current = 'store'
        page.title = APP_NAME
        page.bgcolor = BG
        page.theme_mode = ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed=GREEN)
        page.padding = 0
        page.spacing = 0
        self.header = ft.Container(bgcolor=WHITE, padding=16)
        self.message = ft.Text('', visible=False, size=13)
        self.body = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=15)
        self.shell = ft.Container(content=self.body, padding=22, expand=True)
        page.add(self.header, ft.Container(content=self.message, padding=ft.Padding.symmetric(horizontal=22)), self.shell)
        self.go('store')

    def refresh_header(self):
        nav = [('store','Loja'), ('cart',f'Carrinho ({self.cart.count()})'), ('orders','Pedidos'), ('admin','Gestão')]
        selected = {'checkout':'cart','edit_product':'admin','manage_orders':'admin'}.get(self.current,self.current)
        self.header.content = ft.Row([
            ft.Column([text(APP_NAME, 24, GREEN, True), text('CAFÉS E ACESSÓRIOS', 10, MUTED, True)], spacing=1),
            ft.Row([button(label, lambda e, r=route: self.go(r), primary=route==selected) for route,label in nav], wrap=True, spacing=6)
        ], wrap=True, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    def notify(self, message, error=False):
        self.message.value = message
        self.message.color = RED if error else GREEN
        self.message.visible = True
        self.page.update()

    def go(self, route, product_id=None):
        self.current = route
        self.message.visible = False
        views = {'store': lambda: StoreView(self), 'cart': lambda: CartView(self), 'checkout': lambda: CheckoutView(self), 'orders': lambda: OrdersView(self), 'admin': lambda: AdminView(self), 'manage_orders': lambda: OrdersView(self, True), 'edit_product': lambda: ProductForm(self, product_id)}
        self.body.controls = [views[route]().build()]
        self.refresh_header()
        self.page.update()

    def show_details(self, product):
        self.current = 'store'
        self.message.visible = False
        def add(e):
            try:
                self.cart.add(product.id)
                self.refresh_header()
                self.notify('Produto adicionado ao carrinho.')
            except ValueError as exc:
                self.notify(str(exc), error=True)
        controls = [heading(product.name, product.category)]
        if product.image:
            controls.append(ft.Image(src=product.image, width=420, height=240, fit=ft.BoxFit.CONTAIN, border_radius=12))
        controls += [text(product.description, 17), text(money(product.price_cents), 30, GREEN, True), text(f'Estoque: {product.stock}'), ft.Row([button('Adicionar ao carrinho', add, disabled=not product.stock), button('Voltar ao catálogo', lambda e: self.go('store'), False)], wrap=True)]
        self.body.controls = [panel(ft.Column(controls, spacing=14))]
        self.page.update()

def main(page: ft.Page):
    db = Database()
    db.initialize()
    ShopApp(page, db)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Norte & Grão - loja virtual local')
    parser.add_argument('--web', action='store_true', help='Abrir no navegador')
    args = parser.parse_args()
    if args.web:
        ft.run(main, assets_dir=str(ASSETS), view=ft.AppView.WEB_BROWSER, host='127.0.0.1')
    else:
        ft.run(main, assets_dir=str(ASSETS))
