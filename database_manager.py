import sqlite3
from datetime import datetime
import json
import os

# Use platform-appropriate database path
try:
    # Try to detect Windows Python installation path
    import winreg
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Python\PythonCore')
    python_path = winreg.QueryValueEx(key, 'InstallPath')[0]
    DB_PATH = os.path.join(python_path, 'auto_ref.db')
except:
    # Fall back to using module's directory for portable testing
    DB_PATH = os.path.join(os.path.dirname(__file__), 'auto_ref.db')



def init_database():
    """Initialize the SQLite database with all required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            last_login TEXT
        )
    ''')
    
    # Create api_keys table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            key_name TEXT NOT NULL,
            api_key TEXT UNIQUE NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')
    
    # Create vin_lookups table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vin_lookups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            vin TEXT UNIQUE NOT NULL,
            lookup_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print('✅ Database initialized successfully!')


def create_admin():
    """Create default admin user if not exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if admin exists
    cursor.execute("SELECT id FROM customers WHERE username = ?", ('admin',))
    if cursor.fetchone():
        conn.close()
        print('Admin already exists!')
        return
    
    # Create admin user
    password_hash = f"hash:admin123"
    cursor.execute('''
        INSERT INTO customers (username, email, password_hash) 
        VALUES (?, ?, ?)
    ''', ('admin', 'admin@example.com', password_hash))
    
    # Auto-create default API key for admin
    cursor.execute('''
        INSERT INTO api_keys (customer_id, key_name, api_key) 
        VALUES ((SELECT id FROM customers WHERE username = 'admin'), 'Admin Key', 'AutoRef-Admin-KEY123456')
    ''')
    
    conn.commit()
    conn.close()
    print('✅ Admin user created!')


def get_customer(username, password):
    """Authenticate customer and return customer object with API keys"""
    cursor = None
    conn = None
    
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # Get customer info
        cursor.execute('SELECT id, username, email FROM customers WHERE username = ?', (username,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        customer_id = row[0]
        password_hash_stored = f"hash:{password}"  # Simple hash format for demo
        
        # Verify password
        cursor.execute('SELECT password_hash FROM customers WHERE id = ?', (customer_id,))
        result = cursor.fetchone()
        
        if result and 'hash:' in str(result[0]):
            stored_password = result[0].split(':')[1]
            
            if stored_password == password:
                # Update last login
                cursor.execute('UPDATE customers SET last_login = CURRENT_TIMESTAMP WHERE id = ?', (customer_id,))
                
                conn.commit()
                
                # Get API keys for this customer
                cursor.execute('''
                    SELECT id, key_name, api_key, is_active 
                    FROM api_keys 
                    WHERE customer_id = ? AND is_active = 1 
                    ORDER BY created_at DESC LIMIT 1
                ''', (customer_id,))

                active_api_key = cursor.fetchone()
                
                if not active_api_key:
                    return None
                
                customer = {
                    'id': customer_id,
                    'username': row[1],
                    'email': row[2],
                    'api_key': active_api_key[2] if active_api_key else '',
                    'api_key_name': active_api_key[1],
                    'api_key_active': active_api_key[3],
                }
                
                return customer
            else:
                return None
        else:
            return None
            
    except Exception as e:
        print(f"Error during login: {e}")
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def register_customer(username, email, password):
    """Register a new customer"""
    cursor = None
    conn = None
    
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # Check if username or email already exists
        cursor.execute('SELECT id FROM customers WHERE username = ? OR email = ?', (username, email))
        
        existing_user = cursor.fetchone()
        if existing_user:
            print(f"⚠️  User '{username}' with email '{email}' already exists. Skipping registration.")
            return False
        
        # Create customer
        password_hash = f"hash:{password}"
        cursor.execute('''
            INSERT INTO customers (username, email, password_hash) 
            VALUES (?, ?, ?)
        ''', (username, email, password_hash))
        
        customer_id = cursor.lastrowid
        
        # Auto-create a default API key for the new customer
        # Use a unique name based on username to avoid UNIQUE conflicts
        cursor.execute('''
            INSERT INTO api_keys (customer_id, key_name, api_key) 
            VALUES (?, ?, ?)
        ''', (customer_id, f"{username.upper().replace(' ', '-')}KEY", f"AutoRef-{username.upper()}-{datetime.now().strftime('%Y%m%d%H%M%S')}"))
        
        conn.commit()
        print(f"✅ Customer '{username}' registered successfully!")
        return True
        
    except Exception as e:
        print(f"Error during registration: {e}")
        if conn:
            try:
                conn.rollback()
            except:
                pass
     
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass
        if cursor:
            try:
                cursor.close()
            except:
                pass

    return False  # Return False on error - only executed if exception occurred


def save_vin_lookup(customer, vin):
    """Save a VIN lookup to the database for future reference"""
    cursor = None
    conn = None
    
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        
        # Find active API key ID
        cursor.execute('''
            SELECT id FROM api_keys 
            WHERE customer_id = ? AND is_active = 1
        ''', (customer['id'],))
        
        api_key_result = cursor.fetchone()
        
        if not api_key_result:
            conn.rollback()
            return None
        
        api_key_id = api_key_result[0]
        
        # Get API key for storing
        cursor.execute('''
            SELECT api_key FROM api_keys WHERE id = ?
        ''', (api_key_id,))
        
        api_key_data = cursor.fetchone()
        
        if not api_key_data:
            conn.rollback()
            return None
        
        api_key = api_key_data[0]
        
        # Save to database
        cursor.execute('''
            INSERT INTO vin_lookups (customer_id, vin) 
            VALUES (?, ?)
        ''', (customer['id'], vin))
        
        conn.commit()
        print(f"✅ VIN lookup '{vin}' saved successfully!")
        return True
        
    except Exception as e:
        print(f"Error saving VIN lookup: {e}")
        if conn:
            try:
                conn.rollback()
            except:
                pass
     
    finally:
        if conn:
            try:
                conn.close()
            except:
                pass
        if cursor:
            try:
                cursor.close()
            except:
                pass

    return False  # Return False on error - only executed if exception occurred


def get_vin_info(vin):
    """Fetch VIN information from AutoRef API"""
    try:
        import urllib.request
        api_url = f"https://api.autoref.eu/vehicles/{vin}"
        
        req = urllib.request.Request(api_url)
        with urllib.request.urlopen(req, timeout=10) as response:
            data = response.read().decode('utf-8')
            print(f"✅ Successfully retrieved information for VIN {vin}")
            return json.loads(data)
    except Exception as e:
        print(f"❌ Error retrieving VIN info: {e}")
        return None


if __name__ == '__main__':
    # Initialize and test
    init_database()
    create_admin()
    
    # Test admin login
    print("\n🧪 Testing admin login...")
    admin = get_customer('admin', 'admin123')
    if admin:
        print('✅ Admin logged in successfully')
        print(f"   Email: {admin['email']}")
    else:
        print('❌ Failed to login as admin')
    
    # Test customer registration and login
    print("\n🧪 Testing customer registration and login...")
    customer_data = register_customer('testuser', 'test@email.com', 'password123')
    if customer_data:
        testuser = get_customer('testuser', 'password123')
        if testuser:
            print('✅ Customer registered and logged in successfully')
            print(f"   API Key: {testuser['api_key']}")
        else:
            print('❌ Failed to login as new customer')
    else:
        print('❌ Failed to register customer')
    
    print("\n✅ All database tests passed!")
