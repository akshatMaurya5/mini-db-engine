"""
Query Executor Module
Executes parsed SQL commands using the storage engine and schema manager.
"""

from typing import Dict, List, Any, Optional
from src.storage.storage_engine import StorageEngine
from src.storage.schema_manager import SchemaManager


class QueryExecutor:
    """Executes SQL commands."""
    
    def __init__(self, storage_engine: StorageEngine, schema_manager: SchemaManager):
        """
        Initialize query executor.
        
        Args:
            storage_engine: Storage engine instance
            schema_manager: Schema manager instance
        """
        self.storage = storage_engine
        self.schema = schema_manager
    
    def execute(self, parsed_query: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a parsed SQL command.
        
        Args:
            parsed_query: Parsed query dictionary from SQLParser
            
        Returns:
            Execution result dictionary
        """
        command = parsed_query['command']
        
        if command == 'CREATE':
            return self._execute_create(parsed_query)
        elif command == 'DROP':
            return self._execute_drop(parsed_query)
        elif command == 'INSERT':
            return self._execute_insert(parsed_query)
        elif command == 'SELECT':
            return self._execute_select(parsed_query)
        elif command == 'UPDATE':
            return self._execute_update(parsed_query)
        elif command == 'DELETE':
            return self._execute_delete(parsed_query)
        else:
            raise ValueError(f"Unsupported command: {command}")
    
    def _execute_create(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute CREATE TABLE command."""
        table_name = query['table']
        columns = query['columns']
        
        # Create schema
        self.schema.create_table(table_name, columns)
        
        # Create empty data file
        self.storage.create_table_file(table_name)
        
        return {
            'success': True,
            'message': f"Table '{table_name}' created successfully.",
            'rows_affected': 0
        }
    
    def _execute_drop(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute DROP TABLE command."""
        table_name = query['table']
        
        # Drop schema
        self.schema.drop_table(table_name)
        
        # Drop data file
        self.storage.drop_table_file(table_name)
        
        return {
            'success': True,
            'message': f"Table '{table_name}' dropped successfully.",
            'rows_affected': 0
        }
    
    def _execute_insert(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute INSERT command."""
        table_name = query['table']
        values = query['values']
        
        # Validate and type-cast row
        validated_row = self.schema.validate_row(table_name, values)
        
        # Insert row
        self.storage.insert_row(table_name, validated_row)
        
        return {
            'success': True,
            'message': "1 row inserted.",
            'rows_affected': 1
        }
    
    def _execute_select(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute SELECT command."""
        table_name = query['table']
        columns = query['columns']
        where_clause = query.get('where')
        
        # Get schema
        schema = self.schema.get_schema(table_name)
        schema_columns = [col['name'] for col in schema['columns']]
        
        # Determine column indices
        if columns == ['*']:
            column_indices = None
            result_columns = schema_columns
        else:
            # Validate columns
            self.schema.validate_columns(table_name, columns)
            column_indices = [schema_columns.index(col) for col in columns]
            result_columns = columns
        
        # Build WHERE filter function
        where_func = None
        if where_clause:
            where_func = self._build_where_function(
                where_clause, schema_columns, schema['columns']
            )
        
        # Execute query
        rows = self.storage.select_rows(table_name, column_indices, where_func)
        
        return {
            'success': True,
            'columns': result_columns,
            'rows': rows,
            'message': f"{len(rows)} row(s) returned.",
            'rows_affected': len(rows)
        }
    
    def _execute_update(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute UPDATE command."""
        table_name = query['table']
        updates = query['updates']
        where_clause = query.get('where')
        
        # Validate updates
        validated_updates = self.schema.validate_update(table_name, updates)
        
        # Get schema
        schema = self.schema.get_schema(table_name)
        schema_columns = [col['name'] for col in schema['columns']]
        
        # Build update function
        def update_func(row):
            new_row = row.copy()
            for col_name, value in validated_updates.items():
                col_index = schema_columns.index(col_name)
                new_row[col_index] = value
            return new_row
        
        # Build WHERE filter function
        where_func = None
        if where_clause:
            where_func = self._build_where_function(
                where_clause, schema_columns, schema['columns']
            )
        
        # Execute update
        rows_updated = self.storage.update_rows(table_name, update_func, where_func)
        
        return {
            'success': True,
            'message': f"{rows_updated} row(s) updated.",
            'rows_affected': rows_updated
        }
    
    def _execute_delete(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute DELETE command."""
        table_name = query['table']
        where_clause = query.get('where')
        
        # Get schema
        schema = self.schema.get_schema(table_name)
        schema_columns = [col['name'] for col in schema['columns']]
        
        # Build WHERE filter function
        where_func = None
        if where_clause:
            where_func = self._build_where_function(
                where_clause, schema_columns, schema['columns']
            )
        
        # Execute delete
        rows_deleted = self.storage.delete_rows(table_name, where_func)
        
        return {
            'success': True,
            'message': f"{rows_deleted} row(s) deleted.",
            'rows_affected': rows_deleted
        }
    
    def _build_where_function(self, where_clause: Dict[str, Any], 
                             schema_columns: List[str],
                             column_defs: List[Dict[str, str]]) -> callable:
        """
        Build a filter function from a WHERE clause.
        
        Args:
            where_clause: WHERE clause dictionary
            schema_columns: List of column names
            column_defs: List of column definitions
            
        Returns:
            Filter function that takes a row and returns True/False
        """
        column = where_clause['column']
        operator = where_clause['operator']
        value = where_clause['value']
        
        # Validate column exists
        if column not in schema_columns:
            raise ValueError(f"Column '{column}' does not exist")
        
        col_index = schema_columns.index(column)
        col_type = column_defs[col_index]['type']
        
        # Type-cast the comparison value
        try:
            value = self.schema._cast_value(value, col_type)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid comparison value for column '{column}' (type {col_type}): {value}"
            )
        
        # Build comparison function
        def where_func(row):
            row_value = row[col_index]
            
            if operator == '=':
                return row_value == value
            elif operator == '!=':
                return row_value != value
            elif operator == '<':
                return row_value < value
            elif operator == '>':
                return row_value > value
            elif operator == '<=':
                return row_value <= value
            elif operator == '>=':
                return row_value >= value
            else:
                raise ValueError(f"Unsupported operator: {operator}")
        
        return where_func
