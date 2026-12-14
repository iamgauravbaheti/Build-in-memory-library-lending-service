"""Small varied catalog used by the demo API and its tests."""
from .models import Book, Copy

BOOK_DATA = [
    ("Python", "Guido van Rossum"),
    ("Python Programming", "John Zelle"),
    ("Learning Python", "Mark Lutz"),
    ("Python Crash Course", "Eric Matthes"),
    ("Automate the Boring Stuff with Python", "Al Sweigart"),
    ("Fluent Python", "Luciano Ramalho"),
    ("Effective Python", "Brett Slatkin"),
    ("The Pragmatic Programmer", "David Thomas and Andrew Hunt"),
    ("Clean Code", "Robert C. Martin"),
    ("Clean Architecture", "Robert C. Martin"),
    ("Design Patterns", "Erich Gamma"),
    ("Introduction to Algorithms", "Thomas H. Cormen"),
    ("The Algorithm Design Manual", "Steven Skiena"),
    ("Data Structures and Algorithms in Python", "Michael T. Goodrich"),
    ("Computer Networking: A Top-Down Approach", "James Kurose"),
    ("Operating System Concepts", "Abraham Silberschatz"),
    ("Database System Concepts", "Henry F. Korth"),
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell"),
    ("Deep Learning", "Ian Goodfellow"),
    ("Machine Learning Yearning", "Andrew Ng"),
    ("The C Programming Language", "Brian W. Kernighan"),
    ("C++ Primer", "Stanley B. Lippman"),
    ("Java: The Complete Reference", "Herbert Schildt"),
    ("Web Development with Node and Express", "Ethan Brown"),
    ("Learning React", "Alex Banks and Eve Porcello"),
]


def seed_catalog(book_repository, copies_per_book: int = 2) -> None:
    for index, (title, author) in enumerate(BOOK_DATA, start=1):
        isbn = f"978000000{index:04d}"
        book = Book(title=title, author=author, isbn=isbn)
        book_repository.add(book)
        for copy_number in range(1, copies_per_book + 1):
            book_repository.add_copy(
                Copy(copy_id=f"copy-{index:02d}-{copy_number}", book=book)
            )
