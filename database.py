"""
Database utilities for Links Snap Bot.
Handles PostgreSQL connection and all database operations.
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple
import logging

import config

logger = logging.getLogger(__name__)


class Database:
    """Handles all database operations with connection pooling for Neon free tier."""
    
    def __init__(self):
        """Initialize database connection pool."""
        self.pool = None
        self._init_pool()
        self._init_tables()
    
    def _init_pool(self):
        """Initialize connection pool (optimized for free tier)."""
        try:
            # Small pool size for free tier
            self.pool = SimpleConnectionPool(
                minconn=1,
                maxconn=5,  # Small pool for free tier
                dsn=config.DATABASE_URL
            )
            logger.info("✅ Database connection pool created")
        except Exception as e:
            logger.error(f"❌ Failed to create connection pool: {e}")
            raise
    
    def get_conn(self):
        """Get connection from pool."""
        try:
            return self.pool.getconn()
        except Exception as e:
            logger.error(f"Error getting connection: {e}")
            raise
    
    def put_conn(self, conn):
        """Return connection to pool."""
        try:
            self.pool.putconn(conn)
        except Exception as e:
            logger.error(f"Error returning connection: {e}")
    
    def _init_tables(self):
        """Initialize database tables."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY,
                    username VARCHAR(255),
                    first_name VARCHAR(255),
                    last_name VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total_links INTEGER DEFAULT 0,
                    total_clicks INTEGER DEFAULT 0,
                    notifications_enabled BOOLEAN DEFAULT TRUE
                )
            """)
            
            # Links table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS links (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL,
                    short_code VARCHAR(100) UNIQUE NOT NULL,
                    original_url TEXT NOT NULL,
                    title VARCHAR(255),
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    password_hash VARCHAR(255),
                    clicks INTEGER DEFAULT 0,
                    last_click_at TIMESTAMP,
                    folder_id INTEGER,
                    is_active BOOLEAN DEFAULT TRUE,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                )
            """)
            
            # Tags table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tags (
                    id SERIAL PRIMARY KEY,
                    link_id INTEGER NOT NULL,
                    tag VARCHAR(50) NOT NULL,
                    FOREIGN KEY (link_id) REFERENCES links(id) ON DELETE CASCADE,
                    UNIQUE(link_id, tag)
                )
            """)
            
            # Folders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS folders (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                    UNIQUE(user_id, name)
                )
            """)
            
            # Clicks table (analytics)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clicks (
                    id SERIAL PRIMARY KEY,
                    link_id INTEGER NOT NULL,
                    clicked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ip_address VARCHAR(45),
                    user_agent TEXT,
                    referer TEXT,
                    country VARCHAR(100),
                    city VARCHAR(100),
                    device VARCHAR(50),
                    browser VARCHAR(50),
                    os VARCHAR(50),
                    FOREIGN KEY (link_id) REFERENCES links(id) ON DELETE CASCADE
                )
            """)
            
            # Bio links table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bio_links (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL UNIQUE,
                    username VARCHAR(100) UNIQUE NOT NULL,
                    title VARCHAR(255),
                    description TEXT,
                    avatar_url TEXT,
                    theme VARCHAR(50) DEFAULT 'default',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                )
            """)
            
            # Bio link items table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bio_link_items (
                    id SERIAL PRIMARY KEY,
                    bio_link_id INTEGER NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    url TEXT NOT NULL,
                    position INTEGER DEFAULT 0,
                    is_active BOOLEAN DEFAULT TRUE,
                    FOREIGN KEY (bio_link_id) REFERENCES bio_links(id) ON DELETE CASCADE
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_links_user_id ON links(user_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_links_short_code ON links(short_code)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_clicks_link_id ON clicks(link_id)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_clicks_clicked_at ON clicks(clicked_at)
            """)
            
            conn.commit()
            cursor.close()
            logger.info("✅ Database tables initialized")
            
        except Exception as e:
            logger.error(f"Error initializing tables: {e}")
            conn.rollback()
            raise
        finally:
            self.put_conn(conn)
    
    def create_user(self, user_id: int, username: str, first_name: str, last_name: str) -> bool:
        """Create or update user."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (user_id, username, first_name, last_name)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (user_id) 
                DO UPDATE SET
                    username = EXCLUDED.username,
                    first_name = EXCLUDED.first_name,
                    last_name = EXCLUDED.last_name
            """, (user_id, username, first_name, last_name))
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            conn.rollback()
            return False
        finally:
            self.put_conn(conn)
    
    def create_link(self, user_id: int, short_code: str, original_url: str, 
                    title: str = None, expires_at: datetime = None, 
                    password_hash: str = None, folder_id: int = None) -> Optional[int]:
        """Create a new short link."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO links (user_id, short_code, original_url, title, expires_at, password_hash, folder_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (user_id, short_code, original_url, title, expires_at, password_hash, folder_id))
            
            link_id = cursor.fetchone()[0]
            
            # Update user stats
            cursor.execute("""
                UPDATE users SET total_links = total_links + 1 WHERE user_id = %s
            """, (user_id,))
            
            conn.commit()
            cursor.close()
            return link_id
        except Exception as e:
            logger.error(f"Error creating link: {e}")
            conn.rollback()
            return None
        finally:
            self.put_conn(conn)
    
    def get_link_by_code(self, short_code: str) -> Optional[Dict]:
        """Get link by short code."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT * FROM links WHERE short_code = %s AND is_active = TRUE
            """, (short_code,))
            result = cursor.fetchone()
            cursor.close()
            return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error getting link: {e}")
            return None
        finally:
            self.put_conn(conn)
    
    def get_user_links(self, user_id: int, limit: int = 50, offset: int = 0, 
                       folder_id: int = None) -> List[Dict]:
        """Get user's links."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            if folder_id is not None:
                cursor.execute("""
                    SELECT * FROM links 
                    WHERE user_id = %s AND folder_id = %s AND is_active = TRUE
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                """, (user_id, folder_id, limit, offset))
            else:
                cursor.execute("""
                    SELECT * FROM links 
                    WHERE user_id = %s AND is_active = TRUE
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                """, (user_id, limit, offset))
            
            results = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting user links: {e}")
            return []
        finally:
            self.put_conn(conn)
    
    def record_click(self, link_id: int, ip_address: str = None, user_agent: str = None,
                    referer: str = None, country: str = None, city: str = None,
                    device: str = None, browser: str = None, os: str = None) -> bool:
        """Record a click on a link."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            
            # Insert click record
            cursor.execute("""
                INSERT INTO clicks (link_id, ip_address, user_agent, referer, 
                                  country, city, device, browser, os)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (link_id, ip_address, user_agent, referer, country, city, device, browser, os))
            
            # Update link stats
            cursor.execute("""
                UPDATE links 
                SET clicks = clicks + 1, last_click_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (link_id,))
            
            # Update user stats
            cursor.execute("""
                UPDATE users u
                SET total_clicks = total_clicks + 1
                FROM links l
                WHERE l.id = %s AND u.user_id = l.user_id
            """, (link_id,))
            
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Error recording click: {e}")
            conn.rollback()
            return False
        finally:
            self.put_conn(conn)
    
    def get_link_analytics(self, link_id: int) -> Dict:
        """Get detailed analytics for a link."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Basic stats
            cursor.execute("""
                SELECT COUNT(*) as total_clicks,
                       COUNT(DISTINCT ip_address) as unique_clicks,
                       MAX(clicked_at) as last_click
                FROM clicks
                WHERE link_id = %s
            """, (link_id,))
            basic_stats = dict(cursor.fetchone())
            
            # Geographic distribution
            cursor.execute("""
                SELECT country, COUNT(*) as count
                FROM clicks
                WHERE link_id = %s AND country IS NOT NULL
                GROUP BY country
                ORDER BY count DESC
                LIMIT 10
            """, (link_id,))
            geo_stats = [dict(row) for row in cursor.fetchall()]
            
            # Device distribution
            cursor.execute("""
                SELECT device, COUNT(*) as count
                FROM clicks
                WHERE link_id = %s AND device IS NOT NULL
                GROUP BY device
                ORDER BY count DESC
            """, (link_id,))
            device_stats = [dict(row) for row in cursor.fetchall()]
            
            # Browser distribution
            cursor.execute("""
                SELECT browser, COUNT(*) as count
                FROM clicks
                WHERE link_id = %s AND browser IS NOT NULL
                GROUP BY browser
                ORDER BY count DESC
                LIMIT 5
            """, (link_id,))
            browser_stats = [dict(row) for row in cursor.fetchall()]
            
            # Hourly distribution (last 24 hours)
            cursor.execute("""
                SELECT EXTRACT(HOUR FROM clicked_at) as hour, COUNT(*) as count
                FROM clicks
                WHERE link_id = %s 
                  AND clicked_at >= CURRENT_TIMESTAMP - INTERVAL '24 hours'
                GROUP BY hour
                ORDER BY hour
            """, (link_id,))
            hourly_stats = [dict(row) for row in cursor.fetchall()]
            
            cursor.close()
            
            return {
                'basic': basic_stats,
                'geo': geo_stats,
                'devices': device_stats,
                'browsers': browser_stats,
                'hourly': hourly_stats
            }
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return {}
        finally:
            self.put_conn(conn)
    
    def delete_link(self, link_id: int, user_id: int) -> bool:
        """Delete a link (soft delete)."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE links SET is_active = FALSE
                WHERE id = %s AND user_id = %s
            """, (link_id, user_id))
            success = cursor.rowcount > 0
            conn.commit()
            cursor.close()
            return success
        except Exception as e:
            logger.error(f"Error deleting link: {e}")
            conn.rollback()
            return False
        finally:
            self.put_conn(conn)
    
    def cleanup_expired_links(self) -> int:
        """Clean up expired links."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE links SET is_active = FALSE
                WHERE expires_at IS NOT NULL 
                  AND expires_at < CURRENT_TIMESTAMP
                  AND is_active = TRUE
            """)
            count = cursor.rowcount
            conn.commit()
            cursor.close()
            return count
        except Exception as e:
            logger.error(f"Error cleaning expired links: {e}")
            conn.rollback()
            return 0
        finally:
            self.put_conn(conn)
    
    def cleanup_old_clicks(self, days: int = 90) -> int:
        """Clean up old click records to save space."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM clicks
                WHERE clicked_at < CURRENT_TIMESTAMP - INTERVAL '%s days'
            """, (days,))
            count = cursor.rowcount
            conn.commit()
            cursor.close()
            return count
        except Exception as e:
            logger.error(f"Error cleaning old clicks: {e}")
            conn.rollback()
            return 0
        finally:
            self.put_conn(conn)
    
    def create_folder(self, user_id: int, name: str) -> Optional[int]:
        """Create a folder."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO folders (user_id, name)
                VALUES (%s, %s)
                RETURNING id
            """, (user_id, name))
            folder_id = cursor.fetchone()[0]
            conn.commit()
            cursor.close()
            return folder_id
        except Exception as e:
            logger.error(f"Error creating folder: {e}")
            conn.rollback()
            return None
        finally:
            self.put_conn(conn)
    
    def get_user_folders(self, user_id: int) -> List[Dict]:
        """Get user's folders."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT f.*, COUNT(l.id) as link_count
                FROM folders f
                LEFT JOIN links l ON f.id = l.folder_id AND l.is_active = TRUE
                WHERE f.user_id = %s
                GROUP BY f.id
                ORDER BY f.created_at DESC
            """, (user_id,))
            results = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error getting folders: {e}")
            return []
        finally:
            self.put_conn(conn)
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Get user statistics."""
        conn = self.get_conn()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT * FROM users WHERE user_id = %s
            """, (user_id,))
            result = cursor.fetchone()
            cursor.close()
            return dict(result) if result else {}
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return {}
        finally:
            self.put_conn(conn)


# Global database instance
db = Database()
