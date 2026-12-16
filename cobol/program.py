#!/usr/bin/env python3
"""
Python re-implementation of cobol/src/program.cbl (BOOKFORUM).
Run from the cobol/ directory to match the COBOL working directory
and relative file paths.
"""
import os
import sys

# Record layouts (fixed-length, no delimiters)
# ACCOUNT: 4 + 20 + 10 = 34
# BOOK:    4 + 20 + 4  = 28
# TRANS:   4 + 10 + 4 + 4 = 22
# INPUT:   4 + 4 + 4 + 10 = 22

ACCOUNT_LEN = 34
BOOK_LEN = 28
TRANS_LEN = 22
INPUT_LEN = 22

def read_records(path, rec_len):
    """Read all fixed-length records from a binary file."""
    if not os.path.exists(path):
        return []
    with open(path, 'rb') as f:
        data = f.read()
    records = []
    for i in range(0, len(data), rec_len):
        chunk = data[i:i+rec_len]
        if len(chunk) < rec_len:
            # Pad short final record (COBOL may pad or error; pad with spaces for safety)
            chunk = chunk.ljust(rec_len, b' ')
        records.append(chunk)
    return records

def write_records(path, records, rec_len):
    """Overwrite file with fixed-length records."""
    with open(path, 'wb') as f:
        for rec in records:
            if len(rec) != rec_len:
                rec = rec.ljust(rec_len, b' ')[:rec_len]
            f.write(rec)

def parse_input(path):
    """Read the single INPUT record and extract fields."""
    with open(path, 'rb') as f:
        data = f.read()
    # Pad to full record length if short (as seen in the provided INPUT.DAT)
    if len(data) < INPUT_LEN:
        data = data.ljust(INPUT_LEN, b' ')
    elif len(data) > INPUT_LEN:
        data = data[:INPUT_LEN]
    buyer_id = data[0:4].decode('ascii', errors='replace').rstrip()
    seller_id = data[4:8].decode('ascii', errors='replace').rstrip()
    book_id = data[8:12].decode('ascii', errors='replace').rstrip()
    amount_str = data[12:22].decode('ascii', errors='replace').strip()
    # Numeric amount: take digits, default 0
    digits = ''.join(c for c in amount_str if c.isdigit())
    amount = int(digits) if digits else 0
    return buyer_id, seller_id, book_id, amount

def find_account_index(accounts, acc_id):
    for i, rec in enumerate(accounts):
        rid = rec[0:4].decode('ascii', errors='replace')
        if rid == acc_id:
            return i
    return -1

def find_book_index(books, book_id):
    for i, rec in enumerate(books):
        rid = rec[0:4].decode('ascii', errors='replace')
        if rid == book_id:
            return i
    return -1

def get_balance(rec):
    bal_str = rec[24:34].decode('ascii', errors='replace').strip()
    digits = ''.join(c for c in bal_str if c.isdigit())
    return int(digits) if digits else 0

def set_balance(rec, balance):
    # Balance is PIC 9(10), zero-padded, no sign
    bal_bytes = f"{balance:010d}".encode('ascii')
    return rec[:24] + bal_bytes

def get_owner(rec):
    return rec[24:28].decode('ascii', errors='replace')

def set_owner(rec, owner_id):
    owner_bytes = owner_id.encode('ascii').ljust(4, b' ')[:4]
    return rec[:24] + owner_bytes

def main():
    # Paths relative to cobol/ directory
    base = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(base, 'src', 'INPUT.DAT')
    accounts_path = os.path.join(base, 'data', 'ACCOUNTS.DAT')
    books_path = os.path.join(base, 'data', 'BOOKS.DAT')
    trans_path = os.path.join(base, 'data', 'TRANSACTIONS.DAT')

    if not os.path.exists(input_path):
        print("Error: Input file is empty")
        sys.exit(1)

    buyer_id, seller_id, book_id, amount = parse_input(input_path)

    # Load files
    accounts = read_records(accounts_path, ACCOUNT_LEN)
    books = read_records(books_path, BOOK_LEN)
    transactions = read_records(trans_path, TRANS_LEN)

    # Validation
    buyer_found = find_account_index(accounts, buyer_id) >= 0
    seller_found = find_account_index(accounts, seller_id) >= 0
    book_idx = find_book_index(books, book_id)
    book_found = book_idx >= 0
    valid_owner = False
    if book_found:
        owner = get_owner(books[book_idx])
        valid_owner = (owner == seller_id)

    print(" ")  # COBOL displays a blank line after validation

    if buyer_found and seller_found and book_found and valid_owner:
        # Process transaction
        # Update accounts: subtract from buyer, add to seller
        buyer_idx = find_account_index(accounts, buyer_id)
        seller_idx = find_account_index(accounts, seller_id)
        if buyer_idx >= 0:
            bal = get_balance(accounts[buyer_idx])
            accounts[buyer_idx] = set_balance(accounts[buyer_idx], bal - amount)
        if seller_idx >= 0:
            bal = get_balance(accounts[seller_idx])
            accounts[seller_idx] = set_balance(accounts[seller_idx], bal + amount)

        # Update book owner
        books[book_idx] = set_owner(books[book_idx], buyer_id)

        # Append transaction
        # TRANS: book(4) amount(10) seller(4) buyer(4)
        amount_bytes = f"{amount:010d}".encode('ascii')
        trans_rec = (
            book_id.encode('ascii').ljust(4, b' ')[:4] +
            amount_bytes +
            seller_id.encode('ascii').ljust(4, b' ')[:4] +
            buyer_id.encode('ascii').ljust(4, b' ')[:4]
        )
        transactions.append(trans_rec)

        # Write back
        write_records(accounts_path, accounts, ACCOUNT_LEN)
        write_records(books_path, books, BOOK_LEN)
        write_records(trans_path, transactions, TRANS_LEN)

        print("Transaction completed successfully")
    else:
        print("Transaction failed due to validation errors")

if __name__ == '__main__':
    main()
