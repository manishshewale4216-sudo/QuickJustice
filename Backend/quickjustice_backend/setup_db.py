
import mysql.connector
from mysql.connector import errorcode
import sys

config = {
  'user': 'root',
  'password': '',
  'host': '127.0.0.1',
  'port': 3306,
  'raise_on_warnings': True
}

DB_NAME = 'cyberproject'

try:
    print(f"Attempting to connect to MySQL at {config['host']}...")
    cnx = mysql.connector.connect(**config)
    print("✅ Connected to MySQL Server!")
    
    cursor = cnx.cursor()
    
    try:
        cursor.execute(f"USE {DB_NAME}")
        print(f"✅ Database '{DB_NAME}' already exists.")
    except mysql.connector.Error as err:
        print(f"Database '{DB_NAME}' does not exist.")
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            try:
                cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARACTER SET 'utf8'")
                print(f"✅ Successfully created database '{DB_NAME}'")
            except mysql.connector.Error as err:
                print(f"❌ Failed creating database: {err}")
                exit(1)
        else:
            print(err)
            exit(1)

    cnx.close()
    print("\nSUCCESS: Database setup is complete! You can now run the app.")

except mysql.connector.Error as err:
    if err.errno == errorcode.CR_CONN_HOST_ERROR:
        print("\n❌ CONNECTION REFUSED")
        print("Your MySQL Server is NOT RUNNING.")
        print("Please open XAMPP Control Panel and click 'Start' next to MySQL.")
    else:
        print(f"\n❌ Error: {err}")
    exit(1)
