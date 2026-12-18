import aiosqlite


async def initialize(db):
    await db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY,
            book_id INTEGER UNIQUE NOT NULL,
            title TEXT NOT NULL,
            author TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS books_detail (
            book_id INTEGER PRIMARY KEY REFERENCES books(book_id),
            genre TEXT NOT NULL
        );
    """)


async def exists(db, number):
    return bool(await db.execute_fetchall(
        "SELECT 1 FROM books WHERE book_id = ?", (number,)
    ))


async def save(db, number, title, author, genre):
    try:
        async with db.execute(
            "INSERT INTO books(book_id,title,author) VALUES (?,?,?) "
            "ON CONFLICT(book_id) DO NOTHING", (number, title, author)
        ) as result:
            inserted = result.rowcount == 1
        if inserted:
            await db.execute("INSERT INTO books_detail(book_id,genre) VALUES (?,?)",
                             (number, genre))
        await db.commit()
        return inserted
    except aiosqlite.Error:
        await db.rollback()
        raise


async def records(db):
    return await db.execute_fetchall("""
        SELECT book_id, title, author, genre FROM books
        JOIN books_detail USING(book_id) ORDER BY books.id
    """)
