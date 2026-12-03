"""Unit тестілер: Library класының бизнес-логикасы."""
from datetime import date, timedelta

import pytest

from library.core import FINE_PER_DAY, LOAN_DAYS, MAX_LOANS, Library, LibraryError, calc_fine, demo_library

TODAY = date(2026, 12, 1)


@pytest.fixture
def lib() -> Library:
    return demo_library()


def test_add_book(lib):
    book = lib.add_book("Таза код", "Роберт Мартин", "IT", 2)
    assert book.id == 7 and lib.books[7].copies == 2


@pytest.mark.parametrize("title,author,copies", [("", "Автор", 1), ("Кітап", " ", 1), ("Кітап", "Автор", 0)])
def test_add_book_validation(lib, title, author, copies):
    with pytest.raises(LibraryError):
        lib.add_book(title, author, "IT", copies)


@pytest.mark.parametrize("query,expected", [("Абай", 2), ("абай", 2), ("python", 1), ("жоқ", 0), ("", 6)])
def test_search(lib, query, expected):
    assert len(lib.search(query)) == expected


def test_search_by_genre(lib):
    assert [b.title for b in lib.search(genre="IT")] == ["Python негіздері", "Алгоритмдер"]


def test_borrow_decreases_copies(lib):
    loan = lib.borrow(1, "aigerim", TODAY)
    assert lib.books[1].copies == 2
    assert loan.due_date == TODAY + timedelta(days=LOAN_DAYS)


def test_borrow_unknown_book(lib):
    with pytest.raises(LibraryError, match="табылмады"):
        lib.borrow(99, "aigerim", TODAY)


def test_borrow_no_copies(lib):
    lib.borrow(4, "aigerim", TODAY)
    with pytest.raises(LibraryError, match="дана жоқ"):
        lib.borrow(4, "daniyar", TODAY)


def test_borrow_limit(lib):
    for book_id in range(1, MAX_LOANS + 1):
        lib.borrow(book_id, "aigerim", TODAY)
    with pytest.raises(LibraryError, match="артық"):
        lib.borrow(5, "aigerim", TODAY)


def test_return_restores_copies(lib):
    loan = lib.borrow(2, "aigerim", TODAY)
    assert lib.return_book(loan, TODAY) == 0
    assert lib.books[2].copies == 2 and lib.active_loans("aigerim") == []


def test_return_twice(lib):
    loan = lib.borrow(2, "aigerim", TODAY)
    lib.return_book(loan, TODAY)
    with pytest.raises(LibraryError):
        lib.return_book(loan, TODAY)


def test_return_late_fine(lib):
    loan = lib.borrow(3, "aigerim", TODAY)
    assert lib.return_book(loan, loan.due_date + timedelta(days=3)) == 3 * FINE_PER_DAY


@pytest.mark.parametrize("late,fine", [(-5, 0), (0, 0), (1, 100), (10, 1000)])
def test_calc_fine(late, fine):
    due = date(2026, 12, 15)
    assert calc_fine(due, due + timedelta(days=late)) == fine
