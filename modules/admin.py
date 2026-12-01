import flet as ft
from components.theme import *
from utils.formatting import money, parse_price
from config import CATEGORIES

class AdminView:
    def __init__(self, app):
        self.app = app

    def toggle(self, product):
        self.app.catalog.set_active(product.id, not product.active)
        self.app.go('admin')
        self.app.notify('Visibilidade do produto alterada.')

    def build(self):
        metrics = self.app.orders.metrics()
        cards = [('Pedidos válidos', metrics['count']), ('Valor dos pedidos', money(metrics['total'])), ('A preparar', metrics['pending']), ('Estoque baixo', metrics['low'])]
        stats = ft.Row([panel(ft.Column([text(k, 12, MUTED), text(v, 24, GREEN, True)]), width=200) for k,v in cards], wrap=True)
        products = self.app.catalog.list(include_inactive=True)
        rows = []
        for p in products:
            rows.append(panel(ft.Row([ft.Column([text(p.name, 16, bold=True), text(f'{p.category} | {money(p.price_cents)} | Estoque: {p.stock}', 13, MUTED), text('Ativo' if p.active else 'Inativo', 12, GREEN if p.active else RED)]),
                                      ft.Row([button('Editar', lambda e,p=p: self.app.go('edit_product', p.id), False), button('Desativar' if p.active else 'Ativar', lambda e,p=p: self.toggle(p), False)], wrap=True)], wrap=True)))
        return ft.Column([heading('Painel de gestão', 'Ambiente local demonstrativo. Produtos inativos são ocultados no catálogo.'), stats, ft.Row([button('Novo produto', lambda e: self.app.go('edit_product')), button('Gerenciar pedidos', lambda e: self.app.go('manage_orders'), False)], wrap=True), text('Estoque e produtos', 22, bold=True), *rows], spacing=12)

class ProductForm:
    def __init__(self, app, product_id=None):
        self.app = app
        self.product_id = product_id

    def build(self):
        p = self.app.catalog.get(self.product_id) if self.product_id else None
        name = ft.TextField(label='Nome do produto', value=p.name if p else '', max_length=80)
        cat = dropdown('Categoria', [(c,c) for c in CATEGORIES], p.category if p else CATEGORIES[0])
        desc = ft.TextField(label='Descrição', value=p.description if p else '', multiline=True, min_lines=3, max_length=400)
        price = ft.TextField(label='Preço em reais', value=f'{p.price_cents / 100:.2f}'.replace('.', ',') if p else '', hint_text='39,90')
        stock = ft.TextField(label='Estoque em unidades', value=str(p.stock) if p else '0')
        error = text('', color=RED)
        def save(e):
            try:
                amount = parse_price(price.value or '')
                try:
                    quantity = int(stock.value or '')
                except ValueError:
                    raise ValueError('O estoque deve ser um número inteiro.') from None
                self.app.catalog.save(name.value or '', cat.value, desc.value or '', amount, quantity, self.product_id)
                self.app.go('admin')
                self.app.notify('Produto salvo com sucesso.')
            except ValueError as exc:
                error.value = str(exc)
                self.app.page.update()
        return ft.Column([heading('Editar produto' if p else 'Novo produto', 'Preencha os dados e controle a disponibilidade.'), panel(ft.Column([name, cat, desc, ft.Row([price, stock], wrap=True), error, ft.Row([button('Salvar produto', save), button('Voltar', lambda e: self.app.go('admin'), False)], wrap=True)], spacing=12))])
