import flet as ft

BG = '#F5F3ED'
WHITE = '#FFFFFF'
INK = '#25342E'
MUTED = '#607068'
GREEN = '#244C3B'
LIGHT = '#E6EFE5'
GOLD = '#C69A60'
RED = '#A43434'
LINE = '#E1E5DD'

def text(value, size=14, color=INK, bold=False, **kwargs):
    return ft.Text(value=str(value), size=size, color=color,
                   weight=ft.FontWeight.W_600 if bold else ft.FontWeight.NORMAL, **kwargs)

def button(label, callback, primary=True, disabled=False):
    return ft.Button(content=label, on_click=callback, disabled=disabled,
                     bgcolor=GREEN if primary else LIGHT, color=WHITE if primary else GREEN)

def panel(content, **kwargs):
    return ft.Container(content=content, bgcolor=WHITE, border_radius=16,
                        border=ft.Border.all(1, LINE), padding=18, **kwargs)

def heading(title, subtitle):
    return ft.Column([text(title, 30, bold=True), text(subtitle, 14, MUTED)], spacing=4)

def empty(title, description):
    return panel(ft.Column([text(title, 20, bold=True), text(description, color=MUTED)]))

def dropdown(label, options, value=None, on_change=None, **kwargs):
    return ft.Dropdown(label=label, value=value,
                       options=[ft.DropdownOption(key=k, text=v) for k, v in options],
                       on_select=on_change, **kwargs)
