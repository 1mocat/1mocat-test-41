#!/usr/bin/env python3
"""Apply the book sale described in src/INPUT.DAT to the sequential data files."""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
INPUT = ROOT / "src" / "INPUT.DAT"


def read_records(path: Path, width: int) -> list[bytearray]:
    content = path.read_bytes()
    if len(content) % width:
        raise ValueError(f"{path} contains an incomplete {width}-byte record")
    return [bytearray(content[i : i + width]) for i in range(0, len(content), width)]


def write_records(path: Path, records: list[bytearray]) -> None:
    path.write_bytes(b"".join(records))


def main() -> None:
    input_content = INPUT.read_bytes()
    input_record = input_content.splitlines()[0] if input_content.splitlines() else b""
    if not input_record:
        print("Error: Input file is empty")
        return

    if len(input_record) < 13 or not input_record[12:].strip().isdigit():
        raise ValueError("INPUT.DAT must contain buyer, seller, book, and a numeric amount")
    buyer = input_record[0:4]
    seller = input_record[4:8]
    book = input_record[8:12]
    amount = int(input_record[12:].strip())

    accounts_path = DATA / "ACCOUNTS.DAT"
    books_path = DATA / "BOOKS.DAT"
    transactions_path = DATA / "TRANSACTIONS.DAT"
    accounts = read_records(accounts_path, 34)
    books = read_records(books_path, 28)

    buyer_found = any(bytes(row[0:4]) == buyer for row in accounts)
    seller_found = any(bytes(row[0:4]) == seller for row in accounts)
    matching_books = [row for row in books if bytes(row[0:4]) == book]
    book_found = bool(matching_books)
    valid_owner = any(bytes(row[24:28]) == seller for row in matching_books)

    if not (buyer_found and seller_found and book_found and valid_owner):
        print("Transaction failed due to validation errors")
        return

    for row in accounts:
        account_id = bytes(row[0:4])
        balance = int(row[24:34])
        if account_id == buyer:
            balance -= amount
        if account_id == seller:
            balance += amount
        if account_id == buyer or account_id == seller:
            row[24:34] = f"{balance:010d}".encode("ascii")
    write_records(accounts_path, accounts)

    for row in books:
        if bytes(row[0:4]) == book:
            row[24:28] = buyer
    write_records(books_path, books)

    with transactions_path.open("ab") as stream:
        stream.write(book + f"{amount:010d}".encode("ascii") + seller + buyer)
    print("Transaction completed successfully")


if __name__ == "__main__":
    main()
