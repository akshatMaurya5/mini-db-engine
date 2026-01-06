import shutil
import os
from src.parser.sql_parser import SQLParser
from src.storage.storage_engine import StorageEngine
from src.storage.schema_manager import SchemaManager
from src.executor.query_executor import QueryExecutor
from src.utils.table_formatter import TableFormatter


def cleanup_data():
    """Clean up data directory to ensure a fresh start."""
    if os.path.exists("data"):
        try:
            shutil.rmtree("data")
            print("🧹 Cleaned up existing data directory.")
        except Exception as e:
            print(f"⚠️ Warning: Could not clean up data directory: {e}")


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def execute_and_display(executor, formatter, query, description):
    """Execute a query and display results."""
    print(f"\n📝 {description}")
    print(f"   Query: {query}")
    print("-" * 70)
    
    parser = SQLParser()
    parsed = parser.parse(query)
    result = executor.execute(parsed)
    
    if 'rows' in result and result['rows']:
        table = formatter.format_table(result['columns'], result['rows'])
        print(table)
    
    print(f"✓ {result['message']}")


def main():
    """Run library management system demo."""
    # Ensure fresh start
    cleanup_data()
    
    print_section("Mini DBMS - Library Management System Demo")
    
    # Initialize components
    storage = StorageEngine()
    schema = SchemaManager()
    executor = QueryExecutor(storage, schema)
    formatter = TableFormatter()
    
    # Demo queries
    print_section("Step 1: Create Database Schema")
    
    execute_and_display(
        executor, formatter,
        "CREATE TABLE books (id INT, title VARCHAR, author VARCHAR, year INT, available BOOL)",
        "Creating books table"
    )
    
    execute_and_display(
        executor, formatter,
        "CREATE TABLE members (id INT, name VARCHAR, email VARCHAR, active BOOL)",
        "Creating members table"
    )
    
    print_section("Step 2: Add Books to Library")
    
    books = [
        (1, "The Great Gatsby", "F. Scott Fitzgerald", 1925, True),
        (2, "To Kill a Mockingbird", "Harper Lee", 1960, True),
        (3, "1984", "George Orwell", 1949, False),
        (4, "Pride and Prejudice", "Jane Austen", 1813, True),
        (5, "The Catcher in the Rye", "J.D. Salinger", 1951, True),
    ]
    
    for book_id, title, author, year, available in books:
        execute_and_display(
            executor, formatter,
            f"INSERT INTO books VALUES ({book_id}, '{title}', '{author}', {year}, {available})",
            f"Adding: {title}"
        )
    
    print_section("Step 3: Register Library Members")
    
    members = [
        (1, "Alice Johnson", "alice@email.com", True),
        (2, "Bob Smith", "bob@email.com", True),
        (3, "Charlie Brown", "charlie@email.com", False),
    ]
    
    for member_id, name, email, active in members:
        execute_and_display(
            executor, formatter,
            f"INSERT INTO members VALUES ({member_id}, '{name}', '{email}', {active})",
            f"Registering: {name}"
        )
    
    print_section("Step 4: Query Library Catalog")
    
    execute_and_display(
        executor, formatter,
        "SELECT * FROM books",
        "View all books in library"
    )
    
    execute_and_display(
        executor, formatter,
        "SELECT title, author FROM books WHERE available = TRUE",
        "Find available books"
    )
    
    execute_and_display(
        executor, formatter,
        "SELECT title, year FROM books WHERE year < 1950",
        "Find classic books (published before 1950)"
    )
    
    print_section("Step 5: Member Management")
    
    execute_and_display(
        executor, formatter,
        "SELECT * FROM members",
        "View all members"
    )
    
    execute_and_display(
        executor, formatter,
        "SELECT name, email FROM members WHERE active = TRUE",
        "View active members only"
    )
    
    print_section("Step 6: Update Records")
    
    execute_and_display(
        executor, formatter,
        "UPDATE books SET available = FALSE WHERE id = 1",
        "Book checked out: The Great Gatsby"
    )
    
    execute_and_display(
        executor, formatter,
        "UPDATE members SET active = TRUE WHERE id = 3",
        "Reactivate member: Charlie Brown"
    )
    
    execute_and_display(
        executor, formatter,
        "SELECT title, available FROM books",
        "Check updated book availability"
    )
    
    print_section("Step 7: Advanced Queries")
    
    execute_and_display(
        executor, formatter,
        "SELECT author, title FROM books WHERE year >= 1950",
        "Modern books (1950 onwards)"
    )
    
    execute_and_display(
        executor, formatter,
        "SELECT * FROM books WHERE author = 'George Orwell'",
        "Books by George Orwell"
    )
    
    print_section("Step 8: Database Statistics")
    
    # Show table info
    print("\n📊 Database Summary:")
    print("-" * 70)
    
    tables = schema.list_tables()
    for table in tables:
        table_schema = schema.get_schema(table)
        columns = [f"{col['name']} {col['type']}" for col in table_schema['columns']]
        row_count = storage.get_row_count(table)
        print(f"\n  Table: {table}")
        print(f"  Columns: {', '.join(columns)}")
        print(f"  Rows: {row_count}")
    
    print_section("Demo Complete!")
    print("\n✨ The Mini DBMS successfully demonstrated:")
    print("   • Table creation and schema management")
    print("   • Data insertion with type validation")
    print("   • Complex SELECT queries with WHERE clauses")
    print("   • UPDATE operations")
    print("   • Persistent file-based storage")
    print("\n💾 All data has been saved to the 'data/' directory")
    print("   Run 'python main.py' to interact with this database!\n")


if __name__ == "__main__":
    main()
