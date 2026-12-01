import flet as ft
from components.theme import *
from utils.formatting import money
from config import PAYMENTS

class CartView:
    def __init__(self, app):
        self.app = app

    def change(self, pid, qty):
        try:
            self.app.cart.set_quantity(pid, qty)
            self.app.go('cart')
        except ValueError as exc:
            self.app.notify(str(exc), error=True)

    def build(self):
        lines = self.app.cart.lines()
        if not lines:
            return ft.Column([heading('Seu carrinho', 'Revise os itens antes de comprar.'), empty('Carrinho vazio', 'Adicione produtos para iniciar seu pedido.'), button('Explorar catálogo', lambda e: self.app.go('store'))])
        cards = []
        for p, qty in lines:
            if not p:
                continue
            available = p.active and p.stock >= qty
            info = ft.Column([text(p.name, 17, bold=True), text(money(p.price_cents), 14, MUTED),
                              text('Estoque insuficiente ou produto inativo' if not available else f'{p.stock} disponíveis', 12, RED if not available else MUTED)])
            actions = ft.Row([ft.TextButton(content='−', on_click=lambda e, pid=p.id,q=qty: self.change(pid,q-1)), text(qty, 16, bold=True),
                              ft.TextButton(content='+', disabled=not p.active or qty>=p.stock, on_click=lambda e,pid=p.id,q=qty: self.change(pid,q+1)),
                              ft.TextButton(content='Remover', on_click=lambda e,pid=p.id: self.change(pid,0))], wrap=True)
            cards.append(panel(ft.Column([info, ft.Row([actions, text(money(p.price_cents*qty),18,GREEN,True)], wrap=True, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)])))
        subtotal, shipping, total = self.app.cart.totals()
        summary = panel(ft.Column([text('Resumo do pedido', 21, bold=True), text(f'Subtotal: {money(subtotal)}'), text(f'Frete: {money(shipping)}' if shipping else 'Frete: grátis'), ft.Divider(color=LINE), text(f'Total: {money(total)}', 25, GREEN, True), button('Continuar para pagamento', lambda e: self.app.go('checkout'))]))
        return ft.Column([heading('Seu carrinho', f'{self.app.cart.count()} unidades selecionadas'), *cards, summary, ft.TextButton(content='Continuar comprando', on_click=lambda e: self.app.go('store'))], spacing=12)

class CheckoutView:
    def __init__(self, app):
        self.app = app

    def build(self):
        if not self.app.cart.count():
            return empty('Carrinho vazio', 'Volte ao catálogo antes de finalizar.')
        name = ft.TextField(label='Nome completo', max_length=100)
        contact = ft.TextField(label='Telefone ou e-mail', max_length=100)
        address = ft.TextField(label='Endereço completo de entrega', multiline=True, min_lines=2, max_length=300)
        payment = dropdown('Forma de pagamento', [(p,p) for p in PAYMENTS], 'Pix')
        total = self.app.cart.totals()[2]
        status = text('', color=RED)
        def submit(e):
            if submit_btn.disabled:
                return
            submit_btn.disabled = True
            self.app.page.update()
            try:
                # Recheck the displayed total inside the transactional service.
                order_id = self.app.orders.checkout(dict(self.app.cart.quantities), name.value or '', contact.value or '', address.value or '', payment.value, expected_total=total)
            except ValueError as exc:
                status.value = str(exc)
                submit_btn.disabled = False
                self.app.page.update()
                return
            except Exception:
                submit_btn.disabled = False
                status.value = 'Não foi possível registrar o pedido. Verifique o banco e tente novamente.'
                self.app.page.update()
                return
            self.app.cart.clear()
            self.app.go('orders')
            self.app.notify(f'Pedido #{order_id:04d} registrado com sucesso.')
        submit_btn = button('Confirmar pedido', submit)
        return ft.Column([heading('Finalizar compra', 'Informe os dados para entrega.'), panel(ft.Column([name, contact, address, payment, text('Pagamento demonstrativo: nenhuma cobrança será efetuada.', 13, MUTED), ft.Divider(color=LINE), text(f'Total: {money(total)}', 24, GREEN, True), status, submit_btn, ft.TextButton(content='Voltar ao carrinho', on_click=lambda e: self.app.go('cart'))], spacing=12))], spacing=14)
