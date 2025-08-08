from typing import Literal
from pydantic import BaseModel, HttpUrl


class Book(BaseModel):
    detail_url: HttpUrl
    image_url: HttpUrl
    rating: Literal["One", "Two", "Three", "Four", "Five"]
    title: str
    price: float
    in_stock_availability: bool