from decimal import Decimal, InvalidOperation

def money(cents: int) -> str:
    value = f'{cents / 100:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')
    return f'R$ {value}'

def parse_price(value: str) -> int:
    try:
        raw = value.strip()
        if ',' in raw:
            raw = raw.replace('.', '').replace(',', '.')
        amount = Decimal(raw)
        if not amount.is_finite() or not 0 < amount <= 100000 or amount != amount.quantize(Decimal('0.01')):
            raise ValueError
        return int(amount * 100)
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError('Informe um preço válido, entre 0,01 e 100.000,00, com até duas casas decimais.') from None
