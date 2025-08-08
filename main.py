import asyncio

from crawl4ai import AsyncWebCrawler
from dotenv import load_dotenv

from config import BASE_URL, CSS_SELECTOR, REQUIRED_KEYS
from utils.data_utils import save_books_to_csv, save_books_to_json
from utils.scraper_utils import (
    fetch_and_process_page,
    get_browser_config,
    get_llm_strategy,
)


async def crawl_books():
    print("🚀 Starting venue crawler...")

    browser_config = get_browser_config()
    llm_strategy = get_llm_strategy()
    session_id = "book_crawl_session"

    page_number = 1
    all_books = []
    seen_names = set()

    async with AsyncWebCrawler(config=browser_config) as crawler:
        print("🌐 Browser started, beginning to crawl...")

        while True:
            print(f"\n📄 Processing page {page_number}...")

            books, no_results_found = await fetch_and_process_page(
                crawler,
                page_number,
                BASE_URL,
                CSS_SELECTOR,
                llm_strategy,
                session_id,
                REQUIRED_KEYS,
                seen_names,
            )

            if no_results_found:
                print("🛑 No more books found. Ending crawl.")
                break

            if not books:
                print(f"⚠️  No books extracted from page {page_number}.")
                break

            all_books.extend(books)
            print(f"✅ Added {len(books)} books. Total so far: {len(all_books)}")

            page_number += 1

            print("😴 Sleeping for 2 seconds to be nice to the website...")
            await asyncio.sleep(2)

            print(f"\n💾 Scraping complete! Found {len(all_books)} total books.")

    if all_books:
        # Save to CSV (existing functionality)
        save_books_to_csv(all_books, "complete_books.csv")
        print(f"📊 Saved {len(all_books)} books to 'complete_books.csv'.")

        # Save to JSON for RAG implementation
        save_books_to_json(all_books, "books_data.json")
        print(
            f"📄 Saved {len(all_books)} books to 'books_data.json' for RAG implementation."
        )

    else:
        print("😞 No books were found during the crawl.")

    print("\n📈 AI Usage Statistics:")
    llm_strategy.show_usage()


async def main():
    try:
        await crawl_books()  # Run the main crawling function
        print("\n🎉 Program completed successfully!")
    except Exception as e:
        print(f"❌ An error occurred: {e}")


if __name__ == "__main__":
    load_dotenv()
    asyncio.run(main())
