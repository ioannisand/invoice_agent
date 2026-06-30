"""Throwaway: create the database tables in Postgres.

Run once (or after schema changes):  python scripts/init_db.py
Then refresh adminer — you'll see the `invoices` and `line_items` tables (still empty).
"""

import asyncio

from invoices.db.session import init_db

if __name__ == "__main__":
    asyncio.run(init_db())
    print("Tables created.")
