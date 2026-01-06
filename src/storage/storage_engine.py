"""
Storage Engine Module
Handles persistent file-based storage of table data.
"""

import json
import os
from typing import List, Dict, Any, Optional


class StorageEngine:
    """File-based storage engine for table data."""
    
    def __init__(self, data_dir: str = "data/tables"):
        """
        Initialize storage engine.
        
        Args:
            data_dir: Directory to store table data files
        """
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def create_table_file(self, table_name: str) -> None:
        """
        Create an empty data file for a table.
        
        Args:
            table_name: Name of the table
        """
        data_file = self._get_data_file(table_name)
        with open(data_file, 'w') as f:
            json.dump([], f)
    
    def drop_table_file(self, table_name: str) -> None:
        """
        Delete the data file for a table.
        
        Args:
            table_name: Name of the table
        """
        data_file = self._get_data_file(table_name)
        if os.path.exists(data_file):
            os.remove(data_file)
    
    def insert_row(self, table_name: str, row: List[Any]) -> None:
        """
        Insert a row into a table.
        
        Args:
            table_name: Name of the table
            row: List of values to insert
        """
        rows = self._read_table(table_name)
        rows.append(row)
        self._write_table(table_name, rows)
    
    def select_rows(self, table_name: str, 
                   column_indices: Optional[List[int]] = None,
                   where_func: Optional[callable] = None) -> List[List[Any]]:
        """
        Select rows from a table.
        
        Args:
            table_name: Name of the table
            column_indices: Indices of columns to return (None for all)
            where_func: Function to filter rows (None for no filter)
            
        Returns:
            List of matching rows
        """
        rows = self._read_table(table_name)
        
        # Apply WHERE filter
        if where_func:
            rows = [row for row in rows if where_func(row)]
        
        # Project columns
        if column_indices is not None:
            rows = [[row[i] for i in column_indices] for row in rows]
        
        return rows
    
    def update_rows(self, table_name: str, 
                   update_func: callable,
                   where_func: Optional[callable] = None) -> int:
        """
        Update rows in a table.
        
        Args:
            table_name: Name of the table
            update_func: Function to update a row
            where_func: Function to filter rows (None for all rows)
            
        Returns:
            Number of rows updated
        """
        rows = self._read_table(table_name)
        updated_count = 0
        
        for i, row in enumerate(rows):
            if where_func is None or where_func(row):
                rows[i] = update_func(row)
                updated_count += 1
        
        self._write_table(table_name, rows)
        return updated_count
    
    def delete_rows(self, table_name: str, 
                   where_func: Optional[callable] = None) -> int:
        """
        Delete rows from a table.
        
        Args:
            table_name: Name of the table
            where_func: Function to filter rows (None for all rows)
            
        Returns:
            Number of rows deleted
        """
        rows = self._read_table(table_name)
        
        if where_func is None:
            # Delete all rows
            deleted_count = len(rows)
            self._write_table(table_name, [])
            return deleted_count
        
        # Filter rows to keep
        original_count = len(rows)
        rows = [row for row in rows if not where_func(row)]
        deleted_count = original_count - len(rows)
        
        self._write_table(table_name, rows)
        return deleted_count
    
    def get_row_count(self, table_name: str) -> int:
        """
        Get the number of rows in a table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            Number of rows
        """
        rows = self._read_table(table_name)
        return len(rows)
    
    def _read_table(self, table_name: str) -> List[List[Any]]:
        """Read all rows from a table file."""
        data_file = self._get_data_file(table_name)
        
        if not os.path.exists(data_file):
            return []
        
        with open(data_file, 'r') as f:
            return json.load(f)
    
    def _write_table(self, table_name: str, rows: List[List[Any]]) -> None:
        """Write rows to a table file."""
        data_file = self._get_data_file(table_name)
        
        with open(data_file, 'w') as f:
            json.dump(rows, f, indent=2)
    
    def _get_data_file(self, table_name: str) -> str:
        """Get the file path for a table's data."""
        return os.path.join(self.data_dir, f"{table_name}.json")
