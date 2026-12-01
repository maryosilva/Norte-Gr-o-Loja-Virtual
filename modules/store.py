import flet as ft
from components.theme import *
from components.product_card import product_card
from config import CATEGORIES

class StoreView:
    def __init__(self, app):
        self.app = app
        self.search = ft.TextField(label='Buscar produtos', hint_text='Nome ou descrição', on_change=self.refresh, width=310)
        self.category = dropdown('Categoria', [('all', 'Todas'), *[(c,c) for c in CATEGORIES]], 'all', self.refresh, width=165)
        self.sort = dropdown('Ordenar', [('name','Nome'),('price_asc','Menor preço'),('price_desc','Maior preço')], 'name', self.refresh, width=165)
        self.grid = ft.Row(wrap=True, spacing=14, run_spacing=14, vertical_alignment=ft.CrossAxisAlignment.START)
        self.count = text('', 13, MUTED)
        self.refresh(update=False)

    def refresh(self, e=None, update=True):
        category = self.category.value or 'all'
        products = self.app.catalog.list(self.search.value or '', '' if category == 'all' else category, sort=self.sort.value)
        self.count.value = f'{len(products)} produtos encontrados'
        self.grid.controls = [product_card(p, self.add, self.detail) for p in products] or [empty('Nenhum produto encontrado', 'Tente outro termo ou categoria.')]
        if update:
            self.app.page.update()

    def add(self, product_id):
        try:
            self.app.cart.add(product_id)
            self.app.refresh_header()
            self.app.notify('Produto adicionado ao carrinho.')
        except ValueError as exc:
            self.app.notify(str(exc), error=True)

    def detail(self, product):
        self.app.show_details(product)

    def build(self):
        hero = ft.Container(bgcolor=GREEN, border_radius=18, padding=25, content=ft.Column([
            text('NORTE & GRÃO / CAFÉS ESPECIAIS', 12, '#DBD5A8', True),
            text('Um novo ritual a cada xícara.', 32, WHITE, True),
            text('Explore nossas torras, acessórios e kits selecionados.', 15, '#E5EDE4'),
            text('Frete grátis a partir de R$ 150,00', 13, '#F2D3A5', True),
        ], spacing=8))
        return ft.Column([hero, heading('Explore o catálogo', 'Encontre seu próximo café favorito.'),
                          ft.Row([self.search, self.category, self.sort], wrap=True), self.count, self.grid], spacing=17)
