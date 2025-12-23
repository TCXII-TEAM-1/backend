# Script to add profile_picture column to existing users table
import sqlite3

# Connect to the database
conn = sqlite3.connect('call_center.db')
cursor = conn.cursor()

try:
    # Check if column exists
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'profile_picture' not in columns:
        # Add the profile_picture column
        cursor.execute("ALTER TABLE users ADD COLUMN profile_picture VARCHAR")
        conn.commit()
        print("✓ Successfully added profile_picture column to users table")
    else:
        print("✓ profile_picture column already exists in users table")
        
except Exception as e:
    print(f"✗ Error: {e}")
    conn.rollback()
finally:
    conn.close()
