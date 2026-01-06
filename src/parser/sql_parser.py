"""
SQL Parser Module
Parses SQL-like queries into structured command objects.
"""

import re
from typing import Dict, List, Any, Optional


class SQLParser:
    """Parser for SQL-like queries."""
    
    # Supported SQL commands
    COMMANDS = ['CREATE', 'DROP', 'INSERT', 'SELECT', 'UPDATE', 'DELETE']
    
    # Supported data types
    DATA_TYPES = ['INT', 'FLOAT', 'VARCHAR', 'BOOL']
    
    # Comparison operators
    OPERATORS = ['=', '!=', '<', '>', '<=', '>=']
    
    def __init__(self):
        self.query = ""
        
    def parse(self, query: str) -> Dict[str, Any]:
        """
        Parse a SQL query and return a structured command object.
        
        Args:
            query: SQL query string
            
        Returns:
            Dictionary containing parsed command details
            
        Raises:
            ValueError: If query is invalid
        """
        self.query = query.strip()
        
        if not self.query:
            raise ValueError("Empty query")
        
        # Extract command type
        command = self._get_command()
        
        # Route to appropriate parser
        if command == 'CREATE':
            return self._parse_create()
        elif command == 'DROP':
            return self._parse_drop()
        elif command == 'INSERT':
            return self._parse_insert()
        elif command == 'SELECT':
            return self._parse_select()
        elif command == 'UPDATE':
            return self._parse_update()
        elif command == 'DELETE':
            return self._parse_delete()
        else:
            raise ValueError(f"Unsupported command: {command}")
    
    def _get_command(self) -> str:
        """Extract the command type from the query."""
        first_word = self.query.split()[0].upper()
        if first_word not in self.COMMANDS:
            raise ValueError(f"Invalid command: {first_word}")
        return first_word
    
    def _parse_create(self) -> Dict[str, Any]:
        """
        Parse CREATE TABLE statement.
        Format: CREATE TABLE table_name (col1 TYPE1, col2 TYPE2, ...);
        """
        pattern = r'CREATE\s+TABLE\s+(\w+)\s*\((.*)\)'
        match = re.search(pattern, self.query, re.IGNORECASE)
        
        if not match:
            raise ValueError("Invalid CREATE TABLE syntax")
        
        table_name = match.group(1)
        columns_str = match.group(2)
        
        # Parse column definitions
        columns = []
        for col_def in columns_str.split(','):
            col_def = col_def.strip()
            parts = col_def.split()
            
            if len(parts) != 2:
                raise ValueError(f"Invalid column definition: {col_def}")
            
            col_name, col_type = parts[0], parts[1].upper()
            
            if col_type not in self.DATA_TYPES:
                raise ValueError(f"Unsupported data type: {col_type}")
            
            columns.append({
                'name': col_name,
                'type': col_type
            })
        
        return {
            'command': 'CREATE',
            'table': table_name,
            'columns': columns
        }
    
    def _parse_drop(self) -> Dict[str, Any]:
        """
        Parse DROP TABLE statement.
        Format: DROP TABLE table_name;
        """
        pattern = r'DROP\s+TABLE\s+(\w+)'
        match = re.search(pattern, self.query, re.IGNORECASE)
        
        if not match:
            raise ValueError("Invalid DROP TABLE syntax")
        
        return {
            'command': 'DROP',
            'table': match.group(1)
        }
    
    def _parse_insert(self) -> Dict[str, Any]:
        """
        Parse INSERT statement.
        Format: INSERT INTO table_name VALUES (val1, val2, ...);
        """
        pattern = r'INSERT\s+INTO\s+(\w+)\s+VALUES\s*\((.*)\)'
        match = re.search(pattern, self.query, re.IGNORECASE)
        
        if not match:
            raise ValueError("Invalid INSERT syntax")
        
        table_name = match.group(1)
        values_str = match.group(2)
        
        # Parse values
        values = self._parse_values(values_str)
        
        return {
            'command': 'INSERT',
            'table': table_name,
            'values': values
        }
    
    def _parse_select(self) -> Dict[str, Any]:
        """
        Parse SELECT statement.
        Format: SELECT col1, col2 FROM table_name [WHERE condition];
        """
        # Extract columns
        select_pattern = r'SELECT\s+(.*?)\s+FROM\s+(\w+)'
        match = re.search(select_pattern, self.query, re.IGNORECASE)
        
        if not match:
            raise ValueError("Invalid SELECT syntax")
        
        columns_str = match.group(1).strip()
        table_name = match.group(2)
        
        # Parse columns
        if columns_str == '*':
            columns = ['*']
        else:
            columns = [col.strip() for col in columns_str.split(',')]
        
        # Parse WHERE clause if present
        where_clause = self._parse_where()
        
        return {
            'command': 'SELECT',
            'table': table_name,
            'columns': columns,
            'where': where_clause
        }
    
    def _parse_update(self) -> Dict[str, Any]:
        """
        Parse UPDATE statement.
        Format: UPDATE table_name SET col1=val1, col2=val2 [WHERE condition];
        """
        pattern = r'UPDATE\s+(\w+)\s+SET\s+(.*?)(?:\s+WHERE\s+(.*))?$'
        match = re.search(pattern, self.query, re.IGNORECASE)
        
        if not match:
            raise ValueError("Invalid UPDATE syntax")
        
        table_name = match.group(1)
        set_clause = match.group(2)
        
        # Parse SET clause
        updates = {}
        for assignment in set_clause.split(','):
            assignment = assignment.strip()
            if '=' not in assignment:
                raise ValueError(f"Invalid SET clause: {assignment}")
            
            col, val = assignment.split('=', 1)
            col = col.strip()
            val = val.strip()
            updates[col] = self._parse_value(val)
        
        # Parse WHERE clause if present
        where_clause = self._parse_where()
        
        return {
            'command': 'UPDATE',
            'table': table_name,
            'updates': updates,
            'where': where_clause
        }
    
    def _parse_delete(self) -> Dict[str, Any]:
        """
        Parse DELETE statement.
        Format: DELETE FROM table_name [WHERE condition];
        """
        pattern = r'DELETE\s+FROM\s+(\w+)'
        match = re.search(pattern, self.query, re.IGNORECASE)
        
        if not match:
            raise ValueError("Invalid DELETE syntax")
        
        table_name = match.group(1)
        
        # Parse WHERE clause if present
        where_clause = self._parse_where()
        
        return {
            'command': 'DELETE',
            'table': table_name,
            'where': where_clause
        }
    
    def _parse_where(self) -> Optional[Dict[str, Any]]:
        """
        Parse WHERE clause.
        Format: WHERE column operator value
        """
        where_pattern = r'WHERE\s+(.*?)$'
        match = re.search(where_pattern, self.query, re.IGNORECASE)
        
        if not match:
            return None
        
        condition = match.group(1).strip()
        
        # Find operator
        operator = None
        for op in sorted(self.OPERATORS, key=len, reverse=True):
            if op in condition:
                operator = op
                break
        
        if not operator:
            raise ValueError(f"Invalid WHERE clause: {condition}")
        
        # Split by operator
        parts = condition.split(operator, 1)
        if len(parts) != 2:
            raise ValueError(f"Invalid WHERE clause: {condition}")
        
        column = parts[0].strip()
        value = self._parse_value(parts[1].strip())
        
        return {
            'column': column,
            'operator': operator,
            'value': value
        }
    
    def _parse_values(self, values_str: str) -> List[Any]:
        """Parse comma-separated values."""
        values = []
        current = ""
        in_quotes = False
        
        for char in values_str:
            if char == "'" or char == '"':
                in_quotes = not in_quotes
            elif char == ',' and not in_quotes:
                values.append(self._parse_value(current.strip()))
                current = ""
                continue
            current += char
        
        if current.strip():
            values.append(self._parse_value(current.strip()))
        
        return values
    
    def _parse_value(self, value_str: str) -> Any:
        """Parse a single value and convert to appropriate type."""
        value_str = value_str.strip()
        
        # String (quoted)
        if (value_str.startswith("'") and value_str.endswith("'")) or \
           (value_str.startswith('"') and value_str.endswith('"')):
            return value_str[1:-1]
        
        # Boolean
        if value_str.upper() in ['TRUE', 'FALSE']:
            return value_str.upper() == 'TRUE'
        
        # Integer
        try:
            return int(value_str)
        except ValueError:
            pass
        
        # Float
        try:
            return float(value_str)
        except ValueError:
            pass
        
        # Return as string if all else fails
        return value_str
