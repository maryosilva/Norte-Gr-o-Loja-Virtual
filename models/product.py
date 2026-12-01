from dataclasses import dataclass

@dataclass(frozen=True)
class Product:
    id: int
    name: str
    category: str
    description: str
    price_cents: int
    stock: int
    image: str
    active: int
