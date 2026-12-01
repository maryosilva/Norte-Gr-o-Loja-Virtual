import flet as ft
from components.theme import *
from utils.formatting import money

def product_card(product, on_add, on_detail):
    if product.image:
        image = ft.Image(src=product.image, width=252, height=145, fit=ft.BoxFit.COVER, border_radius=10)
    else:
        image = ft.Container(content=text(product.category, 18, GREEN, True), bgcolor=LIGHT, height=145, padding=25, border_radius=10)
    return panel(ft.Column([
        image,
        text(product.category.upper(), 11, MUTED, True),
        text(product.name, 19, bold=True, max_lines=1),
        ft.Container(content=text(product.description, 12, MUTED, max_lines=2), height=36),
        text(money(product.price_cents), 23, GREEN, True),
        text(f'{product.stock} unidades disponíveis' if product.stock else 'Esgotado', 12, MUTED if product.stock else RED),
        ft.Row([button('Adicionar', lambda e: on_add(product.id), disabled=not product.stock),
                ft.TextButton(content='Detalhes', on_click=lambda e: on_detail(product))], spacing=5),
    ], spacing=8), width=270)
