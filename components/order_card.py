import flet as ft
from components.theme import *
from utils.formatting import money
from services.orders import TRANSITIONS

def order_card(order, items, on_change=None):
    details = [text(f"{i['quantity']} x {i['product_name']}  |  {money(i['unit_price_cents'] * i['quantity'])}", 13) for i in items]
    controls = [ft.Row([text(f"Pedido #{order['id']:04d}", 20, bold=True),
                        ft.Container(content=text(order['status'], 12, GREEN, True), bgcolor=LIGHT, padding=8, border_radius=8)], wrap=True),
                text(f"{order['created_at']}  |  {order['payment']} (simulado)", 12, MUTED),
                text(f"Cliente: {order['customer']}  |  Contato: {order['contact']}"),
                text(f"Entrega: {order['address']}", 13, MUTED), ft.Divider(color=LINE), *details,
                text(f"Produtos: {money(order['subtotal_cents'])}  |  Frete: {money(order['shipping_cents'])}", 13, MUTED),
                text(f"Total: {money(order['total_cents'])}", 18, GREEN, True)]
    if on_change and TRANSITIONS[order['status']]:
        controls.append(ft.Row([button(s, lambda e, s=s: on_change(order['id'], s), primary=s != 'Cancelado') for s in TRANSITIONS[order['status']]], wrap=True))
    return panel(ft.Column(controls, spacing=8))
