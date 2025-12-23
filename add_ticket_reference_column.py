# Script to add reference column to existing tickets table
# Note: SQLite doesn't allow adding UNIQUE constraint with ALTER, so we add without and create index
import sqlite3

# Connect to the database
conn = sqlite3.connect('call_center.db')
cursor = conn.cursor()

try:
    # Check if column exists
    cursor.execute("PRAGMA table_info(tickets)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'reference' not in columns:
        # Add the reference column (without UNIQUE for SQLite)
        cursor.execute("ALTER TABLE tickets ADD COLUMN reference VARCHAR(20)")
        conn.commit()
        print("✓ Successfully added reference column to tickets table")
        
        # Generate references for existing tickets
        cursor.execute("SELECT id FROM tickets WHERE reference IS NULL ORDER BY id")
        tickets = cursor.fetchall()
        
        from datetime import datetime
        current_year = datetime.now().year
        
        for i, (ticket_id,) in enumerate(tickets, 1):
            reference = f"REF-{current_year}-{i:06d}"
            cursor.execute("UPDATE tickets SET reference = ? WHERE id = ?", (reference, ticket_id))
        
        conn.commit()
        print(f"✓ Generated references for {len(tickets)} existing tickets")
        
        # Create a unique index for the reference column
        try:
            cursor.execute("CREATE UNIQUE INDEX idx_tickets_reference ON tickets(reference)")
            conn.commit()
            print("✓ Created unique index on reference column")
        except Exception as idx_err:
            print(f"Note: Index creation skipped - {idx_err}")
    else:
        print("✓ reference column already exists in tickets table")
        
except Exception as e:
    print(f"✗ Error: {e}")
    conn.rollback()
finally:
    conn.close()
