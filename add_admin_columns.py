# Script to add role and is_active columns to users table
# and add hashed_password and is_active columns to admin_users table
import sqlite3

conn = sqlite3.connect('call_center.db')
cursor = conn.cursor()

try:
    # Check and add columns to users table
    cursor.execute("PRAGMA table_info(users)")
    user_columns = [column[1] for column in cursor.fetchall()]
    
    if 'role' not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN role VARCHAR(10) DEFAULT 'client'")
        print("✓ Added 'role' column to users table")
    else:
        print("• 'role' column already exists in users table")
    
    if 'is_active' not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1")
        print("✓ Added 'is_active' column to users table")
    else:
        print("• 'is_active' column already exists in users table")
    
    conn.commit()
    
    # Check and add columns to admin_users table
    cursor.execute("PRAGMA table_info(admin_users)")
    admin_columns = [column[1] for column in cursor.fetchall()]
    
    if 'hashed_password' not in admin_columns:
        cursor.execute("ALTER TABLE admin_users ADD COLUMN hashed_password VARCHAR")
        print("✓ Added 'hashed_password' column to admin_users table")
    else:
        print("• 'hashed_password' column already exists in admin_users table")
    
    if 'is_active' not in admin_columns:
        cursor.execute("ALTER TABLE admin_users ADD COLUMN is_active BOOLEAN DEFAULT 1")
        print("✓ Added 'is_active' column to admin_users table")
    else:
        print("• 'is_active' column already exists in admin_users table")
    
    conn.commit()
    print("\n✓ Database migration completed successfully!")
    
except Exception as e:
    print(f"✗ Error: {e}")
    conn.rollback()
finally:
    conn.close()
