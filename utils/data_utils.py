import csv
import datetime

from models.Book import Book


def is_duplicate_book(book_name: str, seen_names: set) -> bool:
    return book_name in seen_names


def is_complete_book(book: dict, required_keys: list) -> bool:
    return all(key in book for key in required_keys)


def save_books_to_csv(books: list, filename: str):
    if not books:
        print("No Books Found.")
        return

    fieldnames = Book.model_fields.keys()

    with open(file=filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()

        writer.writerows(books)

    print(f"Saved {len(books)} books to '{filename}'.")


def save_books_to_json(books: list, filename: str):
    """Save books data to JSON file for RAG implementation"""
    if not books:
        print("No Books Found.")
        return

    import json
    
    # Convert books to JSON-serializable format
    books_data = []
    for book in books:
        # Convert any non-serializable objects to strings
        book_dict = {}
        for key, value in book.items():
            if hasattr(value, '__str__'):
                book_dict[key] = str(value)
            else:
                book_dict[key] = value
        books_data.append(book_dict)
    
    # Add metadata for RAG implementation
    json_data = {
        "metadata": {
            "total_books": len(books),
            "scraped_at": str(datetime.datetime.now()),
            "source": "books.toscrape.com",
            "description": "Book data scraped for RAG implementation"
        },
        "books": books_data
    }
    
    with open(file=filename, mode="w", encoding="utf-8") as file:
        json.dump(json_data, file, indent=2, ensure_ascii=False)

    print(f"Saved {len(books)} books to '{filename}' for RAG implementation.")



