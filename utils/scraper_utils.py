import json
import os
from typing import Dict, List, Set, Tuple


from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CrawlerRunConfig,
    CacheMode,
    LLMConfig,
    LLMExtractionStrategy,
    types,
)

from models.Book import Book
from utils.data_utils import is_complete_book, is_duplicate_book


def get_browser_config() -> BrowserConfig:
    return BrowserConfig(browser_type="chromium", headless=False, verbose=True)


def get_llm_strategy() -> LLMExtractionStrategy:
    return LLMExtractionStrategy(
        llm_config=LLMConfig(
            provider="gemini/gemini-2.0-flash", api_token=os.getenv("GEMINI_API_KEY")
        ),
        instruction="""Extract all book card objects with the following fields:

IMPORTANT: Pay close attention to the HTML structure and extract data exactly as specified below.

- title: Extract from the alt attribute of the book image or the link text
- detail_url: Extract the full URL from the book's link href attribute (should start with https://books.toscrape.com/catalogue/)
- image_url: Extract the full URL from the book's image src attribute (should start with https://books.toscrape.com/media/)
- price: Extract the price value from the price_color paragraph, remove the £ symbol and convert to float (e.g., "£51.77" becomes 51.77)
- rating: CRITICAL - Look for <p class="star-rating X"> where X is One, Two, Three, Four, or Five. Extract ONLY the word after "star-rating" (One, Two, Three, Four, or Five)
- in_stock_availability: CRITICAL - Look for <p class="instock availability"> element. If it contains "In stock" text, set to true. If it contains "Out of stock" text, set to false.

HTML Structure Reference:
- Rating: <p class="star-rating One"> or <p class="star-rating Two"> etc.
- Availability: <p class="instock availability"><i class="icon-ok"></i>In stock</p>
- Price: <p class="price_color">£51.77</p>

DO NOT extract button text for availability. Only look at the paragraph with class "instock availability".""",
        schema=Book.model_json_schema(),
        extraction_type="schema",
        input_format="markdown",
        verbose=True,
    )


async def check_no_results(crawler: AsyncWebCrawler, url: str, session_id: str) -> bool:
    result = await crawler.arun(
        url=url,
        config=CrawlerRunConfig(session_id=session_id, cache_mode=CacheMode.BYPASS),
    )

    if result.success:
        if "404 Not Found" in result.cleaned_html:
            return True

    else:
        print(f"Error fetching page for '404 Not Found' check: {result.error_message}")

    return False


async def fetch_and_process_page(
    crawler: AsyncWebCrawler,
    page_number: int,
    base_url: str,
    css_selector: str,
    llm_strategy: LLMExtractionStrategy,
    session_id: str,
    required_keys: List[str],
    seen_names: Set[str],
) -> Tuple[List[Dict], bool]:
    url = f"{base_url}page-{page_number}.html"
    print(f"Loading page {page_number}...")
    no_results = await check_no_results(crawler, url, session_id)
    if no_results:
        print("Found 'No Results Found' message. Stopping here.")
        return [], True

    result = await crawler.arun(
        url=url,
        config=CrawlerRunConfig(
            extraction_strategy=llm_strategy,
            css_selector=css_selector,
            cache_mode=CacheMode.BYPASS,
            session_id=session_id,
        ),
    )

    if not (result.success and result.extracted_content):
        print(f"Error fetching page {page_number}: {result.error_message}")
        return [], False

    extracted_data = json.loads(result.extracted_content)

    if not extracted_data:
        print(f"No venues found on page {page_number}.")
        return [], False

    print("Extracted data:", extracted_data)

    complete_books = []

    for book in extracted_data:
        print(f"Processing Book: {book}")
        if book.get("error") is False:
            book.pop("error", None)

        if not is_complete_book(book, required_keys):
            print(f"Skipping incomplete book: {book}")
            continue

        if is_duplicate_book(book["title"], seen_names):
            print(f"Duplicate Book '{book["title"]}' found. Skipping...")
            continue

        seen_names.add(book["title"])
        complete_books.append(book)

    if not complete_books:
        print(f"No complete books found on page {page_number}.")
        return [], False

    print(f"Extracted {len(complete_books)} books from page {page_number}.")
    return complete_books, False
