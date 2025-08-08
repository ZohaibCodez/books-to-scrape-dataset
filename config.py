BASE_URL = "https://books.toscrape.com/catalogue/"

CSS_SELECTOR = "[class^='product_pod']"

REQUIRED_KEYS = [
    "detail_url",
    "image_url",
    "rating",
    "title",
    "price",
    "in_stock_availability",
]
