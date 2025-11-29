# db.py
import mysql.connector

# Database connection details
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Soni@2003", 
    "database": "lawyer_network"
}

def get_db_connection():
    """Establishes and returns a new database connection."""
    try:
        # Use the config dictionary to connect
        mydb = mysql.connector.connect(**DB_CONFIG)
        return mydb
    except Exception as e:
        print("Error connecting to database:", e) 
        return None