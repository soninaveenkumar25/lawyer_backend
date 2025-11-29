from flask import Flask, request, jsonify
from flask_cors import CORS
from functools import wraps
from db import get_db_connection
import mysql.connector

print("Starting app...")

app = Flask(__name__)
CORS(app)



def with_db_connection(f):
    """Decorator to handle connection, cursor, commit, and close for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        mydb = get_db_connection()
        if mydb is None:
            return jsonify({"error": "Could not connect to database"}), 500

        try:
            cursor = mydb.cursor(dictionary=True)
            result = f(mydb, cursor, *args, **kwargs)
            # Commit changes if successful (important for INSERT, UPDATE, DELETE)
            mydb.commit() 
            return result
        except mysql.connector.Error as e:
            mydb.rollback()
            print(f"Database error (MySQL): {e}")
            return jsonify({"error": str(e)}), 500
        except Exception as e:
            mydb.rollback()
            print(f"General error: {e}")
            return jsonify({"error": str(e)}), 500
        finally:
            if mydb and mydb.is_connected():
                mydb.close()
    return decorated_function



@app.route("/")
def home():
    return "Backend is running!"


# --- LAWYER REGISTRATION ---
@app.route("/add_lawyer", methods=["POST"])
@with_db_connection
def add_lawyer(mydb, cursor):
    data = request.json
    name = data.get("name")
    mobile = data.get("mobile")
    lawyer_type = data.get("lawyer_type")
    location = data.get("location")
    bar_council_no = data.get("bar_council_no")

    if not all([name, mobile, lawyer_type, location, bar_council_no]):
        return jsonify({"error": "Missing required fields"}), 400
    
    
    photo = data.get("photo", None) 

    sql = """
        INSERT INTO lawyers (name, mobile, lawyer_type, location, bar_council_no, photo) 
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (name, mobile, lawyer_type, location, bar_council_no, photo))
    
    # Successfully added lawyer
    return jsonify({"message": "Lawyer added successfully"})

# --- LAWYER SEARCH ---
@app.route("/search_lawyer", methods=["GET"])
@with_db_connection
def search_lawyer(mydb, cursor):
    # 1. Get query parameters from the URL
    location = request.args.get("location", "")
    lawyer_type = request.args.get("casetype", "") 
    
    # Base query starts with a neutral condition (1=1)
    sql = "SELECT * FROM lawyers WHERE 1=1"
    
    # List to hold dynamic WHERE clauses and their parameter values
    where_clauses = []
    params = []

    # 2. Build the WHERE clause dynamically
    if location:
        where_clauses.append("location = %s")
        params.append(location)
    
    if lawyer_type:
        where_clauses.append("lawyer_type = %s")
        params.append(lawyer_type)
        
    # 3. Combine clauses into the final SQL
    if where_clauses:
        sql += " AND " + " AND ".join(where_clauses)
        
    # Execute the final query
    cursor.execute(sql, params)
    results = cursor.fetchall()
    
    return jsonify(results)

# --- CUSTOMER REGISTRATION ---
@app.route("/add_customer", methods=["POST"])
@with_db_connection
def add_customer(mydb, cursor):
    data = request.json
    name = data.get("name")
    mobile = data.get("mobile")
    case_type = data.get("case_type")
    location = data.get("location")

    if not all([name, mobile, case_type, location]):
        return jsonify({"error": "Missing required fields"}), 400

    sql = "INSERT INTO customers (name, mobile, case_type, location) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (name, mobile, case_type, location))
    
    return jsonify({"message": "Customer added successfully"})

# --- LAWYER LOGIN ENDPOINT ---
@app.route('/login', methods=['POST'])
@with_db_connection
def login(mydb, cursor):
    data = request.get_json()
    username = data.get('username') 
    password = data.get('password') 

    # Simple validation (ensure both fields are provided)
    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    # NOTE: We assume 'mobile' is the username and 'bar_council_no' is the password for this test
    query = """
    SELECT name, lawyer_id
    FROM lawyers
    WHERE mobile = %s AND bar_council_no = %s
    """
    cursor.execute(query, (username, password))
    lawyer = cursor.fetchone()
    
    if lawyer:
        # Login successful
        return jsonify({
            "message": "Login successful",
            "lawyer_id": lawyer['lawyer_id'],
            "name": lawyer['name']
        }), 200
    else:
        # Login failed
        return jsonify({"error": "Invalid mobile number or bar council number"}), 401


# --- NEW ENDPOINT: LAWYER PROFILE DETAILS (THE MISSING PIECE) ---
@app.route("/get_lawyer_details/<int:lawyer_id>", methods=["GET"])
@with_db_connection
def get_lawyer_details(mydb, cursor, lawyer_id):
    """Fetches details for a specific lawyer by ID."""
    # This query retrieves ALL lawyer details to display on the profile page
    sql = "SELECT * FROM lawyers WHERE lawyer_id = %s"
    cursor.execute(sql, (lawyer_id,))
    # fetchone() returns a dictionary because of the dictionary=True setting in the decorator
    lawyer = cursor.fetchone() 
    
    if lawyer:
        return jsonify(lawyer), 200
    else:
        return jsonify({"error": f"Lawyer with ID {lawyer_id} not found"}), 404

if __name__ == '__main__':
    app.run(debug=True)