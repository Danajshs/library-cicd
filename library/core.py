"""Кітапхана жүйесінің бизнес-логикасы (unit тестілерге арналған таза Python)."""
from dataclasses import dataclass, field
from datetime import date, timedelta

LOAN_DAYS = 14
FINE_PER_DAY = 100  # тг
MAX_LOANS = 3


class LibraryError(Exception):
    """Кітапхана операциясының қатесі."""


@dataclass
class Book:
    id: int
    title: str
    author: str
    genre: str
    copies: int = 1


@dataclass
class Loan:
    book_id: int
    member: str
    loan_date: date
    due_date: date
    returned: bool = False


@dataclass
class Library:
    books: dict[int, Book] = field(default_factory=dict)
    loans: list[Loan] = field(default_factory=list)

    def add_book(self, title: str, author: str, genre: str, copies: int = 1) -> Book:
        if not title.strip() or not author.strip():
            raise LibraryError("Атауы мен авторы бос болмауы керек")
        if copies < 1:
            raise LibraryError("Дана саны 1-ден кем болмауы керек")
        book = Book(len(self.books) + 1, title.strip(), author.strip(), genre, copies)
        self.books[book.id] = book
        return book

    def search(self, query: str = "", genre: str = "") -> list[Book]:
        q = query.lower()
        return [b for b in self.books.values()
                if (q in b.title.lower() or q in b.author.lower()) and (not genre or b.genre == genre)]

    def active_loans(self, member: str) -> list[Loan]:
        return [ln for ln in self.loans if ln.member == member and not ln.returned]

    def borrow(self, book_id: int, member: str, today: date | None = None) -> Loan:
        today = today or date.today()
        book = self.books.get(book_id)
        if book is None:
            raise LibraryError("Кітап табылмады")
        if book.copies <= 0:
            raise LibraryError("Қолжетімді дана жоқ")
        if len(self.active_loans(member)) >= MAX_LOANS:
            raise LibraryError(f"Бір оқырман {MAX_LOANS} кітаптан артық ала алмайды")
        book.copies -= 1
        loan = Loan(book_id, member, today, today + timedelta(days=LOAN_DAYS))
        self.loans.append(loan)
        return loan

    def return_book(self, loan: Loan, today: date | None = None) -> int:
        """Кітапты қайтарады және айыппұлды (тг) қайтарады."""
        if loan.returned:
            raise LibraryError("Кітап бұрын қайтарылған")
        loan.returned = True
        self.books[loan.book_id].copies += 1
        return calc_fine(loan.due_date, today or date.today())


def calc_fine(due: date, today: date) -> int:
    return (today - due).days * FINE_PER_DAY  # ӘДЕЙІ ҚАТЕ: max(0, ...) алынып тасталды


DEMO_BOOKS = [
    ("Абай жолы", "Мұхтар Әуезов", "Роман", 3),
    ("Көшпенділер", "Ілияс Есенберлин", "Роман", 2),
    ("Python негіздері", "Марк Лутц", "IT", 2),
    ("Алгоритмдер", "Томас Кормен", "IT", 1),
    ("Қазақ хандығы", "Нұрсұлтан Нұрманов", "Тарих", 1),
    ("Қара сөздер", "Абай Құнанбайұлы", "Философия", 2),
]


def demo_library() -> Library:
    lib = Library()
    for title, author, genre, copies in DEMO_BOOKS:
        lib.add_book(title, author, genre, copies)
    return lib
