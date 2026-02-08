"""SQLite database module for audit logs and other persistent data."""
import sqlite3
from datetime import datetime
from typing import List, Dict, Any
import threading


class DatabaseManager:
    """Manages SQLite database connections and operations."""
    
    def __init__(self, db_path: str = "flare_guardian.db"):
        """Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._local = threading.local()
        self.init_db()
    
    def init_db(self):
        """Initialize database tables."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create audit logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                db_index TEXT NOT NULL,
                status TEXT NOT NULL,
                details TEXT DEFAULT ''
            )
        """)
        
        # Create index for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp ON audit_logs(timestamp)
        """)
        
        conn.commit()
        conn.close()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get thread-local database connection."""
        if not hasattr(self._local, 'connection'):
            self._local.connection = sqlite3.connect(
                self.db_path,
                check_same_thread=False
            )
            self._local.connection.row_factory = sqlite3.Row  # Enable dict-like access
        return self._local.connection
    
    def close_connection(self):
        """Close thread-local database connection."""
        if hasattr(self._local, 'connection'):
            self._local.connection.close()
            delattr(self._local, 'connection')
    
    def log_event(self, event_type: str, db_index: str, status: str, details: str = '') -> int:
        """Log an event to the audit trail.
        
        Args:
            event_type: Type of event (e.g., PRICE_UPDATE, TEE_ATTESTATION)
            db_index: Database index/reference
            status: Status of the event
            details: Additional details about the event
            
        Returns:
            ID of the created log entry
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT INTO audit_logs (timestamp, event_type, db_index, status, details)
            VALUES (?, ?, ?, ?, ?)
        """, (timestamp, event_type, db_index, status, details))
        
        log_id = cursor.lastrowid or 0  # Ensure we return an integer
        conn.commit()
        
        return log_id
    
    def get_latest_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get the most recent audit logs.
        
        Args:
            limit: Maximum number of logs to return
            
        Returns:
            List of log entries sorted by timestamp (newest first)
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, timestamp, event_type as eventType, db_index as dbIndex, status
            FROM audit_logs
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        logs: List[Dict[str, Any]] = []
        for row in rows:
            logs.append({
                'id': row['id'],
                'timestamp': row['timestamp'],
                'eventType': row['eventType'],
                'dbIndex': row['dbIndex'],
                'status': row['status']
            })
        
        return logs
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Remove logs older than specified number of days.
        
        Args:
            days_to_keep: Number of days to keep logs for
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cutoff_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        cutoff_date = cutoff_date.strftime('%Y-%m-%d')
        
        cursor.execute("""
            DELETE FROM audit_logs
            WHERE timestamp < datetime('now', '-{} days')
        """.format(days_to_keep))
        
        conn.commit()


# Global database instance
db_manager = DatabaseManager()


def get_db():
    """Get the global database instance."""
    return db_manager