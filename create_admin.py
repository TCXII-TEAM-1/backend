# Script to create an initial admin user
# Run this once to create your first admin
import sqlite3
import sys
sys.path.insert(0, '.')

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# Admin credentials - CHANGE THESE!
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin123"  # Change this to a secure password
ADMIN_NOM = "Admin"
ADMIN_PRENOM = "System"

conn = sqlite3.connect('call_center.db')
cursor = conn.cursor()

try:
    # Check if admin already exists
    cursor.execute("SELECT id FROM admin_users WHERE email = ?", (ADMIN_EMAIL,))
    existing = cursor.fetchone()
    
    if existing:
        print(f"✗ Admin with email {ADMIN_EMAIL} already exists (ID: {existing[0]})")
    else:
        # Hash the password
        hashed_password = pwd_context.hash(ADMIN_PASSWORD)
        
        # Insert admin
        cursor.execute("""
            INSERT INTO admin_users (email, nom, prenom, hashed_password, is_active, created_at, updated_at)
            VALUES (?, ?, ?, ?, 1, datetime('now'), datetime('now'))
        """, (ADMIN_EMAIL, ADMIN_NOM, ADMIN_PRENOM, hashed_password))
        
        conn.commit()
        admin_id = cursor.lastrowid
        print(f"✓ Admin created successfully!")
        print(f"  ID: {admin_id}")
        print(f"  Email: {ADMIN_EMAIL}")
        print(f"  Password: {ADMIN_PASSWORD}")
        print(f"\n⚠️  IMPORTANT: Change the password in this file before production!")
        
except Exception as e:
    print(f"✗ Error: {e}")
    conn.rollback()
finally:
    conn.close()
