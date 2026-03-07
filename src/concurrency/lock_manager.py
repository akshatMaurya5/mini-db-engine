"""
Lock Manager Module
Implements a lock manager for concurrency control.

Supports:
- Shared (S) locks for reading
- Exclusive (X) locks for writing
- Table-level and row-level locking
- Deadlock detection via wait-for graph
- Transaction-based lock management
"""

import threading
import time
from enum import Enum
from typing import Dict, Set, Optional, List, Tuple
from collections import defaultdict


class LockMode(Enum):
    """Lock modes."""
    SHARED = "S"       # Multiple readers allowed
    EXCLUSIVE = "X"    # Single writer, no readers


class LockRequest:
    """Represents a lock request from a transaction."""

    def __init__(self, txn_id: int, lock_mode: LockMode):
        self.txn_id = txn_id
        self.lock_mode = lock_mode
        self.granted = False
        self.event = threading.Event()

    def __repr__(self):
        status = "GRANTED" if self.granted else "WAITING"
        return f"LockRequest(txn={self.txn_id}, mode={self.lock_mode.value}, {status})"


class LockTable:
    """
    Lock table for a single lockable resource.
    Manages the queue of lock requests for that resource.
    """

    def __init__(self):
        self.requests: List[LockRequest] = []
        self.granted_mode: Optional[LockMode] = None
        self.shared_count = 0

    def can_grant(self, mode: LockMode) -> bool:
        """Check if a new lock request can be immediately granted."""
        if not self.requests:
            return True

        # Check for any waiting requests (FIFO ordering)
        has_waiting = any(not r.granted for r in self.requests)

        if mode == LockMode.SHARED:
            # Can grant shared if no exclusive lock held and no waiters
            if self.granted_mode == LockMode.EXCLUSIVE:
                return False
            if has_waiting:
                return False  # respect FIFO
            return True
        else:
            # Exclusive: only if nothing is currently held
            return len(self.requests) == 0

    def add_request(self, request: LockRequest) -> bool:
        """
        Add a lock request. Returns True if immediately granted.
        """
        if self.can_grant(request.lock_mode):
            request.granted = True
            request.event.set()
            self.requests.append(request)

            if request.lock_mode == LockMode.EXCLUSIVE:
                self.granted_mode = LockMode.EXCLUSIVE
            else:
                self.shared_count += 1
                self.granted_mode = LockMode.SHARED

            return True
        else:
            self.requests.append(request)
            return False

    def release(self, txn_id: int) -> None:
        """Release all locks held by a transaction on this resource."""
        released_requests = [r for r in self.requests if r.txn_id == txn_id and r.granted]
        self.requests = [r for r in self.requests if r.txn_id != txn_id]

        for r in released_requests:
            if r.lock_mode == LockMode.SHARED:
                self.shared_count -= 1
            elif r.lock_mode == LockMode.EXCLUSIVE:
                self.granted_mode = None

        # Update granted mode
        if not self.requests:
            self.granted_mode = None
            self.shared_count = 0
        elif self.shared_count == 0:
            has_granted = any(r.granted for r in self.requests)
            if not has_granted:
                self.granted_mode = None

        # Try to grant waiting requests
        self._process_waiting()

    def _process_waiting(self) -> None:
        """Process waiting requests in FIFO order."""
        for request in self.requests:
            if request.granted:
                continue

            if self.can_grant_for_waiting(request.lock_mode):
                request.granted = True
                request.event.set()
                if request.lock_mode == LockMode.EXCLUSIVE:
                    self.granted_mode = LockMode.EXCLUSIVE
                    break  # only one exclusive at a time
                else:
                    self.shared_count += 1
                    self.granted_mode = LockMode.SHARED
            else:
                break  # FIFO: stop at first ungranted

    def can_grant_for_waiting(self, mode: LockMode) -> bool:
        """Check if a waiting request can now be granted."""
        granted_exclusive = any(
            r.granted and r.lock_mode == LockMode.EXCLUSIVE
            for r in self.requests
        )
        granted_any = any(r.granted for r in self.requests)

        if mode == LockMode.SHARED:
            return not granted_exclusive
        else:
            return not granted_any


class DeadlockDetector:
    """
    Detects deadlocks using a wait-for graph.
    If transaction A is waiting for a resource held by transaction B,
    there's an edge A -> B in the wait-for graph.
    """

    def __init__(self):
        self._graph: Dict[int, Set[int]] = defaultdict(set)

    def add_edge(self, waiter: int, holder: int) -> None:
        """Add a wait-for edge."""
        if waiter != holder:
            self._graph[waiter].add(holder)

    def remove_node(self, txn_id: int) -> None:
        """Remove a transaction from the graph."""
        self._graph.pop(txn_id, None)
        for edges in self._graph.values():
            edges.discard(txn_id)

    def has_cycle(self) -> Optional[List[int]]:
        """
        Detect cycles in the wait-for graph using DFS.
        Returns a list of transaction IDs forming a cycle, or None.
        """
        visited: Set[int] = set()
        rec_stack: Set[int] = set()
        path: List[int] = []

        def dfs(node: int) -> Optional[List[int]]:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in self._graph.get(node, set()):
                if neighbor not in visited:
                    result = dfs(neighbor)
                    if result:
                        return result
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    return path[cycle_start:]

            path.pop()
            rec_stack.discard(node)
            return None

        for node in list(self._graph.keys()):
            if node not in visited:
                result = dfs(node)
                if result:
                    return result

        return None


class DeadlockError(Exception):
    """Raised when a deadlock is detected."""
    pass


class LockTimeoutError(Exception):
    """Raised when a lock request times out."""
    pass


class LockManager:
    """
    Central lock manager for the DBMS.
    
    Manages shared and exclusive locks on resources (tables, rows).
    Supports deadlock detection and lock timeout.
    
    Usage:
        lm = LockManager()
        lm.acquire_lock(txn_id=1, resource="users", mode=LockMode.SHARED)
        # ... do work ...
        lm.release_all_locks(txn_id=1)
    """

    def __init__(self, deadlock_detection: bool = True, lock_timeout: float = 5.0):
        """
        Initialize the lock manager.
        
        Args:
            deadlock_detection: Whether to detect deadlocks
            lock_timeout: Max seconds to wait for a lock
        """
        self._lock = threading.Lock()
        self._lock_tables: Dict[str, LockTable] = {}
        self._txn_locks: Dict[int, Set[str]] = defaultdict(set)
        self._deadlock_detector = DeadlockDetector() if deadlock_detection else None
        self._lock_timeout = lock_timeout
        self._next_txn_id = 1

    def begin_transaction(self) -> int:
        """
        Begin a new transaction.
        
        Returns:
            A unique transaction ID
        """
        with self._lock:
            txn_id = self._next_txn_id
            self._next_txn_id += 1
            return txn_id

    def acquire_lock(self, txn_id: int, resource: str, 
                     mode: LockMode = LockMode.SHARED) -> bool:
        """
        Acquire a lock on a resource.
        
        Args:
            txn_id: Transaction ID
            resource: Resource identifier (e.g., "table:users" or "row:users:5")
            mode: Lock mode (SHARED or EXCLUSIVE)
            
        Returns:
            True if lock was acquired
            
        Raises:
            DeadlockError: If acquiring would cause a deadlock
            LockTimeoutError: If lock could not be acquired within timeout
        """
        request = LockRequest(txn_id, mode)

        with self._lock:
            # Get or create lock table for this resource
            if resource not in self._lock_tables:
                self._lock_tables[resource] = LockTable()

            lock_table = self._lock_tables[resource]

            # Check for lock upgrade (S -> X)
            existing = [r for r in lock_table.requests 
                       if r.txn_id == txn_id and r.granted]
            if existing:
                if existing[0].lock_mode == mode:
                    return True  # already hold this lock
                if existing[0].lock_mode == LockMode.SHARED and mode == LockMode.EXCLUSIVE:
                    # Lock upgrade attempt
                    pass  # continue with normal acquisition

            # Try to grant
            granted = lock_table.add_request(request)

            if granted:
                self._txn_locks[txn_id].add(resource)
                return True

            # Need to wait - check for deadlock first
            if self._deadlock_detector:
                # Add wait-for edges
                holders = [r.txn_id for r in lock_table.requests 
                          if r.granted and r.txn_id != txn_id]
                for h in holders:
                    self._deadlock_detector.add_edge(txn_id, h)

                cycle = self._deadlock_detector.has_cycle()
                if cycle:
                    # Deadlock! Abort this transaction (victim)
                    lock_table.requests.remove(request)
                    self._deadlock_detector.remove_node(txn_id)
                    raise DeadlockError(
                        f"Deadlock detected! Cycle: {' -> '.join(map(str, cycle))}. "
                        f"Transaction {txn_id} aborted."
                    )

        # Wait for the lock to be granted
        if request.event.wait(timeout=self._lock_timeout):
            with self._lock:
                self._txn_locks[txn_id].add(resource)
                if self._deadlock_detector:
                    self._deadlock_detector.remove_node(txn_id)
            return True
        else:
            # Timeout
            with self._lock:
                if resource in self._lock_tables:
                    self._lock_tables[resource].requests = [
                        r for r in self._lock_tables[resource].requests
                        if r is not request
                    ]
                if self._deadlock_detector:
                    self._deadlock_detector.remove_node(txn_id)
            raise LockTimeoutError(
                f"Lock timeout for transaction {txn_id} on resource '{resource}'"
            )

    def release_lock(self, txn_id: int, resource: str) -> None:
        """Release a specific lock held by a transaction."""
        with self._lock:
            if resource in self._lock_tables:
                self._lock_tables[resource].release(txn_id)
                self._txn_locks[txn_id].discard(resource)

                # Cleanup empty lock tables
                if not self._lock_tables[resource].requests:
                    del self._lock_tables[resource]

            if self._deadlock_detector:
                self._deadlock_detector.remove_node(txn_id)

    def release_all_locks(self, txn_id: int) -> None:
        """Release all locks held by a transaction."""
        with self._lock:
            resources = list(self._txn_locks.get(txn_id, set()))
            for resource in resources:
                if resource in self._lock_tables:
                    self._lock_tables[resource].release(txn_id)
                    if not self._lock_tables[resource].requests:
                        del self._lock_tables[resource]

            self._txn_locks.pop(txn_id, None)

            if self._deadlock_detector:
                self._deadlock_detector.remove_node(txn_id)

    def get_lock_info(self) -> Dict:
        """Get current lock state for monitoring."""
        with self._lock:
            info = {
                'active_resources': len(self._lock_tables),
                'active_transactions': len(self._txn_locks),
                'resources': {}
            }
            for resource, lt in self._lock_tables.items():
                info['resources'][resource] = {
                    'granted': [str(r) for r in lt.requests if r.granted],
                    'waiting': [str(r) for r in lt.requests if not r.granted],
                }
            return info

    def table_lock(self, txn_id: int, table_name: str, 
                   mode: LockMode = LockMode.SHARED) -> bool:
        """Convenience method to lock an entire table."""
        return self.acquire_lock(txn_id, f"table:{table_name}", mode)

    def row_lock(self, txn_id: int, table_name: str, row_id: int,
                 mode: LockMode = LockMode.SHARED) -> bool:
        """Convenience method to lock a specific row."""
        return self.acquire_lock(txn_id, f"row:{table_name}:{row_id}", mode)
