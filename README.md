# Mini Relational Database Management System (DBMS)

A simplified relational database management system implemented in Python that mimics core DBMS functionality like MySQL.

## 🎯 Features

- **Table Management**: CREATE and DROP tables with custom schemas
- **Data Manipulation**: INSERT, UPDATE, DELETE with validation
- **Query Processing**: SELECT with WHERE clause (=, !=, <, >, <=, >=)
- **Persistent Storage**: File-based storage that survives restarts
- **Interactive CLI**: SQL-like command interface with tabular output

## 🚀 Quick Start

### Run the Demo (Recommended)
See the DBMS in action with a library management example:
```bash
python demo.py
```

This creates sample tables (books, members), inserts data, and demonstrates all SQL operations.
**Note:** This script will reset the database (delete existing data) each time it runs.

### Run the Interactive CLI
```bash
python main.py
```

You'll see:
```
Mini DBMS v1.0
Type 'EXIT' or 'QUIT' to exit
Type 'HELP' for available commands
Type 'SHOW TABLES' to list all tables

mini-db>
```

## 📊 Supported SQL Commands

```sql
-- Create table
CREATE TABLE users (id INT, name VARCHAR, age INT, active BOOL);

-- Insert data
INSERT INTO users VALUES (1, 'Alice', 25, TRUE);

-- Query data
SELECT * FROM users;
SELECT name, age FROM users WHERE age > 20;

-- Update records
UPDATE users SET age = 26 WHERE id = 1;

-- Delete records
DELETE FROM users WHERE active = FALSE;

-- Drop table
DROP TABLE users;

-- Show all tables
SHOW TABLES;
```

### Supported Data Types
- `INT` - Integer numbers
- `FLOAT` - Floating-point numbers
- `VARCHAR` - Variable-length strings
- `BOOL` - Boolean values (TRUE/FALSE)

### WHERE Clause Operators
- `=` - Equal to
- `!=` - Not equal to
- `<` - Less than
- `>` - Greater than
- `<=` - Less than or equal
- `>=` - Greater than or equal

## ✨ Example Session

```
mini-db> CREATE TABLE students (id INT, name VARCHAR, gpa FLOAT);
Table 'students' created successfully.

mini-db> INSERT INTO students VALUES (1, 'Alice', 3.8);
1 row inserted.

mini-db> INSERT INTO students VALUES (2, 'Bob', 3.5);
1 row inserted.

mini-db> SELECT * FROM students WHERE gpa > 3.6;
+----+-------+-----+
| id | name  | gpa |
+----+-------+-----+
| 1  | Alice | 3.8 |
+----+-------+-----+
1 row(s) returned.

mini-db> UPDATE students SET gpa = 4.0 WHERE id = 1;
1 row(s) updated.

mini-db> DELETE FROM students WHERE id = 2;
1 row(s) deleted.

mini-db> SHOW TABLES;

Tables (1):
----------------------------------------
  students (id INT, name VARCHAR, gpa FLOAT) - 1 row(s)

mini-db> EXIT
Goodbye!
```

## 📁 Project Structure

```
mini-db/
├── src/
│   ├── parser/
│   │   └── sql_parser.py       # SQL query parser
│   ├── storage/
│   │   ├── storage_engine.py   # File-based storage
│   │   └── schema_manager.py   # Schema validation
│   ├── executor/
│   │   └── query_executor.py   # Query execution
│   └── utils/
│       └── table_formatter.py  # Result formatting
├── data/                        # Database files (auto-created)
│   ├── schemas/                 # Table schemas (.json)
│   └── tables/                  # Table data (.json)
├── main.py                      # Interactive CLI
├── demo.py                      # Demo script
└── README.md
```

## 🛠️ Technical Details

### Architecture
```
User Input (SQL)
    ↓
SQL Parser (tokenize & parse)
    ↓
Query Executor (validate & plan)
    ↓
Schema Manager ←→ Storage Engine
    ↓
File System (JSON files)
```

### Components
1. **SQL Parser** - Converts SQL strings into structured command objects using regex
2. **Schema Manager** - Manages table metadata, validates data types, enforces constraints
3. **Storage Engine** - Handles persistent file-based storage with JSON format
4. **Query Executor** - Coordinates query execution across components
5. **Table Formatter** - Formats results as ASCII tables

### Implementation
- **Language**: Python 3.8+ (no external dependencies)
- **Storage**: JSON-based file storage for easy debugging
- **Query Processing**: Sequential scan (no indexing)
- **Type System**: Runtime type checking and casting

## 🎓 Learning Outcomes

This project demonstrates fundamental DBMS concepts:
- SQL parsing and query processing
- Schema management and type validation
- Persistent file-based storage
- Query execution with filtering and projection
- Data type enforcement

## 💡 Usage Tips

1. **Strings**: Use single or double quotes for string values
   ```sql
   INSERT INTO users VALUES (1, 'Alice', 'alice@email.com');
   ```

2. **Multi-line queries**: Queries can span multiple lines. End with semicolon:
   ```sql
   mini-db> CREATE TABLE products (
        ->   id INT,
        ->   name VARCHAR,
        ->   price FLOAT
        -> );
   ```

3. **Case insensitive**: SQL keywords are case-insensitive
   ```sql
   select * from users;  -- Works fine
   SELECT * FROM users;  -- Also works
   ```

4. **Data persistence**: All data is saved to disk in the `data/` directory and persists across sessions

## 🔧 Future Enhancements

- Indexing (B+ trees, hash tables)
- JOIN operations
- Transactions (BEGIN, COMMIT, ROLLBACK)
- Aggregate functions (COUNT, SUM, AVG)
- Multi-condition WHERE clauses (AND/OR)
- ORDER BY and GROUP BY
- Primary keys and foreign keys

## 🐛 Troubleshooting

**Q: I get "Table does not exist" error**
- Use `SHOW TABLES` to see available tables
- Make sure you created the table first with `CREATE TABLE`

**Q: I get "Invalid value for column" error**
- Check that your data types match the schema
- Strings must be quoted: `'text'` or `"text"`
- Booleans must be TRUE or FALSE

**Q: Where is my data stored?**
- Schemas: `data/schemas/[table_name].json`
- Data: `data/tables/[table_name].json`

**Q: How do I reset the database?**
- Delete the `data/` directory
- Or use `DROP TABLE` for specific tables

## 📝 License

This is an educational project. Feel free to use and modify for learning purposes.
