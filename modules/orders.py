import flet as ft
from components.theme import *
from components.order_card import order_card

class OrdersView:
    def __init__(self, app, admin=False):
        self.app = app
        self.admin = admin

    def update_status(self, order_id, status):
        try:
            self.app.orders.change_status(order_id, status)
            self.app.go('manage_orders')
            self.app.notify('Status atualizado.')
        except ValueError as exc:
            self.app.notify(str(exc), error=True)

    def build(self):
        orders = self.app.orders.list()
        title = 'Gerenciar pedidos' if self.admin else 'Histórico de pedidos'
        items = [order_card(o, self.app.orders.items(o['id']), self.update_status if self.admin else None) for o in orders]
        return ft.Column([heading(title, 'Pedidos registrados neste banco local.'), *(items or [empty('Nenhum pedido registrado', 'Os pedidos aparecerão aqui após a primeira compra.')])], spacing=12)
