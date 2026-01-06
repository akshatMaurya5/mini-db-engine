"""
Mini Relational Database Management System (DBMS)
Main CLI entry point.
"""

import sys
from src.parser.sql_parser import SQLParser
from src.storage.storage_engine import StorageEngine
from src.storage.schema_manager import SchemaManager
from src.executor.query_executor import QueryExecutor
from src.utils.table_formatter import TableFormatter


class MiniDBMS:
    """Main DBMS class with CLI interface."""
    
    VERSION = "1.0"
    
    def __init__(self):
        """Initialize the DBMS components."""
        self.parser = SQLParser()
        self.storage = StorageEngine()
        self.schema = SchemaManager()
        self.executor = QueryExecutor(self.storage, self.schema)
        self.formatter = TableFormatter()
    
    def start(self):
        """Start the interactive CLI."""
        print(f"Mini DBMS v{self.VERSION}")
        print("Type 'EXIT' or 'QUIT' to exit")
        print("Type 'HELP' for available commands")
        print("Type 'SHOW TABLES' to list all tables")
        print()
        
        while True:
            try:
                # Read query
                query = self._read_query()
                
                if not query:
                    continue
                
                # Check for special commands
                if query.upper() in ['EXIT', 'QUIT']:
                    print("Goodbye!")
                    break
                
                if query.upper() == 'HELP':
                    self._show_help()
                    continue
                
                if query.upper() == 'SHOW TABLES':
                    self._show_tables()
                    continue
                
                # Parse and execute query
                self._execute_query(query)
                
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def _read_query(self) -> str:
        """Read a SQL query from user input."""
        query = input("mini-db> ").strip()
        
        # Handle multi-line queries (ending with semicolon)
        while query and not query.endswith(';'):
            line = input("      -> ").strip()
            query += " " + line
        
        # Remove trailing semicolon
        if query.endswith(';'):
            query = query[:-1].strip()
        
        return query
    
    def _execute_query(self, query: str):
        """Parse and execute a SQL query."""
        try:
            # Parse query
            parsed_query = self.parser.parse(query)
            
            # Execute query
            result = self.executor.execute(parsed_query)
            
            # Display result
            if result['success']:
                if 'rows' in result:
                    # SELECT query - display table
                    if result['rows']:
                        table = self.formatter.format_table(
                            result['columns'], 
                            result['rows']
                        )
                        print(table)
                    print(result['message'])
                else:
                    # Other queries - display message
                    print(result['message'])
            else:
                print(f"Error: {result.get('message', 'Unknown error')}")
                
        except Exception as e:
            print(f"Error: {e}")
    
    def _show_help(self):
        """Display help information."""
        help_text = """
Available Commands:
-------------------
CREATE TABLE table_name (col1 TYPE1, col2 TYPE2, ...);
  - Create a new table with specified columns
  - Supported types: INT, FLOAT, VARCHAR, BOOL

DROP TABLE table_name;
  - Delete a table and all its data

INSERT INTO table_name VALUES (val1, val2, ...);
  - Insert a new row into a table

SELECT col1, col2 FROM table_name [WHERE condition];
  - Query data from a table
  - Use * to select all columns
  - WHERE clause supports: =, !=, <, >, <=, >=

UPDATE table_name SET col1=val1, col2=val2 [WHERE condition];
  - Update existing rows

DELETE FROM table_name [WHERE condition];
  - Delete rows from a table

SHOW TABLES;
  - List all tables in the database

HELP;
  - Show this help message

EXIT or QUIT;
  - Exit the DBMS

Examples:
---------
CREATE TABLE users (id INT, name VARCHAR, age INT);
INSERT INTO users VALUES (1, 'Alice', 25);
SELECT * FROM users WHERE age > 20;
UPDATE users SET age = 26 WHERE id = 1;
DELETE FROM users WHERE age < 18;
DROP TABLE users;
"""
        print(help_text)
    
    def _show_tables(self):
        """Display all tables in the database."""
        tables = self.schema.list_tables()
        
        if not tables:
            print("No tables found.")
            return
        
        print(f"\nTables ({len(tables)}):")
        print("-" * 40)
        for table in tables:
            schema = self.schema.get_schema(table)
            columns = [f"{col['name']} {col['type']}" for col in schema['columns']]
            row_count = self.storage.get_row_count(table)
            print(f"  {table} ({', '.join(columns)}) - {row_count} row(s)")
        print()


def main():
    """Main entry point."""
    dbms = MiniDBMS()
    dbms.start()


if __name__ == "__main__":
    main()
