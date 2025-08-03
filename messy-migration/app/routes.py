from flask import Blueprint, request, jsonify
from app.db import get_db
from app.models import User

bp = Blueprint('api', __name__, url_prefix='/')

# Helper to convert SQLite Row to a dictionary
def user_to_dict(user_row):
    if user_row is None:
        return None
    return {
        'id': user_row['id'],
        'name': user_row['name'],
        'email': user_row['email']
        # Do NOT include the password hash
    }

@bp.route('/users', methods=['GET'])
def get_all_users():
    db = get_db()
    users = db.execute('SELECT id, name, email FROM users').fetchall()
    return jsonify([user_to_dict(user) for user in users]), 200

@bp.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    db = get_db()
    user = db.execute(
        'SELECT id, name, email FROM users WHERE id = ?', (user_id,)
    ).fetchone()
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user_to_dict(user)), 200

@bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or not all(k in data for k in ('name', 'email', 'password')):
        return jsonify({"error": "Missing data: name, email, and password are required"}), 400

    name = data['name']
    email = data['email']
    password = data['password']

    hashed_password = User.hash_password(password)
    db = get_db()
    try:
        cursor = db.execute(
            'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
            (name, email, hashed_password)
        )
        db.commit()
    except db.IntegrityError:
        return jsonify({"error": f"User with email {email} already exists"}), 409

    new_user = {'id': cursor.lastrowid, 'name': name, 'email': email}
    return jsonify(new_user), 201

@bp.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid data"}), 400

    name = data.get('name')
    email = data.get('email')

    if not name and not email:
        return jsonify({"error": "No fields to update"}), 400

    db = get_db()
    # Check if user exists
    user = db.execute('SELECT id FROM users WHERE id = ?', (user_id,)).fetchone()
    if user is None:
        return jsonify({"error": "User not found"}), 404
    
    query = 'UPDATE users SET '
    params = []
    if name:
        query += 'name = ?, '
        params.append(name)
    if email:
        query += 'email = ?, '
        params.append(email)
    
    query = query.rstrip(', ') + ' WHERE id = ?'
    params.append(user_id)

    db.execute(query, tuple(params))
    db.commit()

    return jsonify({"message": "User updated successfully"}), 200

@bp.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    db = get_db()
    result = db.execute('DELETE FROM users WHERE id = ?', (user_id,))
    db.commit()
    if result.rowcount == 0:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"message": f"User {user_id} deleted"}), 200

@bp.route('/search', methods=['GET'])
def search_users():
    name = request.args.get('name')
    if not name:
        return jsonify({"error": "Please provide a 'name' query parameter"}), 400
    
    db = get_db()
    search_term = f'%{name}%'
    users = db.execute(
        "SELECT id, name, email FROM users WHERE name LIKE ?", (search_term,)
    ).fetchall()
    return jsonify([user_to_dict(user) for user in users]), 200

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not all(k in data for k in ('email', 'password')):
        return jsonify({"error": "Missing email or password"}), 400

    email = data['email']
    password = data['password']

    user_row = User.get_by_email(email)

    if user_row and User.check_password(user_row['password'], password):
        return jsonify({"status": "success", "user_id": user_row['id']}), 200
    else:
        return jsonify({"status": "failed", "error": "Invalid credentials"}), 401