import sqlite3
import re
from datetime import datetime
from typing import List

class Storage:
    def __init__(self, db_path: str = "tags.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.execute("PRAGMA foreign_keys = ON")
        
        # Register REGEXP function for SQLite
        self.conn.create_function("REGEXP", 2, lambda expr, item: re.search(expr, item, re.IGNORECASE) is not None)
        
        self._init_db()

    def _init_db(self):
        """Initializes the database schema."""
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                title TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tag TEXT NOT NULL,
                page_id INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(page_id) REFERENCES pages(id)
            )
        ''')
        self.conn.commit()

    def save(self, url: str, title: str, tags: List[str]):
        """
        Saves a list of tags for a given URL and title.
        Inserts the page and then creates separate rows for each tag.
        Tags are cleaned by converting to lowercase and removing non-alphanumeric characters.
        """
        if not tags:
            return

        # Clean tags: lowercase and keep only alphanumeric characters
        cleaned_tags = []
        for tag in tags:
            cleaned = self.cleanup_tag(tag)
            if cleaned:
                cleaned_tags.append(cleaned)
        
        if not cleaned_tags:
            return

        cursor = self.conn.cursor()
        
        # Insert page entry
        cursor.execute('INSERT INTO pages (url, title) VALUES (?, ?)', (url, title))
        page_id = cursor.lastrowid
        
        now = datetime.now().isoformat()
        
        # Insert each tag linked to the page
        data = [(tag, page_id, now) for tag in cleaned_tags]
        cursor.executemany('''
            INSERT INTO tags (tag, page_id, timestamp)
            VALUES (?, ?, ?)
        ''', data)
        self.conn.commit()

    def cleanup_tag(self, tag: str) -> str:
        return re.sub(r'[^a-zA-Z0-9]', '', tag.lower())

    def get_all(self):
        """Returns all entries in the database."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT t.tag, p.url, p.title, t.timestamp 
            FROM tags t 
            JOIN pages p ON t.page_id = p.id 
            ORDER BY t.timestamp DESC
        ''')
        return cursor.fetchall()

    def get_by_tag(self, tag_pattern: str):
        """Returns all entries where tag matches the regular expression."""
        clean_pattern = self.cleanup_tag(tag_pattern)
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT DISTINCT p.url, p.title, t.timestamp 
            FROM tags t 
            JOIN pages p ON t.page_id = p.id 
            WHERE t.tag REGEXP ?
            ORDER BY t.timestamp DESC
        ''', (clean_pattern,))
        return cursor.fetchall()

    def close(self):
        """Closes the database connection."""
        self.conn.close()

if __name__ == "__main__":
    # Quick test
    storage = Storage(":memory:") # Use in-memory DB for testing
    storage.save("https://example.com", "Example Page", ["Python!", "SQLite-DB", "Tags 2024", "!!!"])
    
    entries = storage.get_all()
    print(f"Stored {len(entries)} entries:")
    for entry in entries:
        print(entry)

    print("\nEntries for tag regex '^py.*':")
    python_entries = storage.get_by_tag("^py.*")
    for entry in python_entries:
        print(entry)

    print("\nEntries for tag regex '2024$':")
    date_entries = storage.get_by_tag("2024$")
    for entry in date_entries:
        print(entry)

    storage.close()
