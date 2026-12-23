# Setup Guide - COBOL/Python Re-implementation

Run the Python implementation from any working directory with Python 3.8 or newer:

```sh
python cobol/program.py
```

The script reads the first record in `cobol/src/INPUT.DAT`. It updates fixed-width
account and book records in `cobol/data/` when the buyer and seller exist and the
seller owns the requested book. A successful transaction is appended to
`TRANSACTIONS.DAT`. Input and data files use the layouts declared in
`cobol/src/program.cbl`.

The obsolete, corrupt `data/app.db` has been removed. The standalone validator
can be run with:

```sh
python scripts/validate_data.py
```

The original COBOL implementation can be compiled with GnuCOBOL 3 from the
`cobol/` directory using `cobc -x -o program src/program.cbl`, then run as
`./program` (or `program.exe` on Windows).
