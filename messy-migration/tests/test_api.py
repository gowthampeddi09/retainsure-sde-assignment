import pytest 
from app import create_app

@pytest.fixture
def app(tmp_path):
    """Create and configure a new app instance for each test."""
    # Create a temporary database file in a unique directory for the test
    db_path = tmp_path / "test.db"
    
    # Configure the app to use the temporary database
    app = create_app({
        'TESTING': True,
        'DATABASE': db_path,
    })

    # Create the database schema within the application context
    with app.app_context():
        from app.db import get_db
        db = get_db()
        db.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        ''')
        db.commit()

    yield app

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


def test_health_check(client):
    """Test the health check endpoint."""
    rv = client.get('/')
    assert rv.status_code == 200
    assert b"User Management System: Healthy" in rv.data

def test_get_user_not_found(client):
    """Test getting a user that does not exist."""
    rv = client.get('/user/999')
    assert rv.status_code == 404
    json_data = rv.get_json()
    assert 'User not found' in json_data['error']

def test_create_user_missing_data(client):
    """Test creating a user with missing fields."""
    rv = client.post('/users', json={'name': 'Test'})
    assert rv.status_code == 400
    json_data = rv.get_json()
    assert 'Missing data' in json_data['error']

def test_create_and_get_user(client):
    """Test creating a new user and then retrieving them."""
    # Create user
    new_user_data = {'name': 'Test User', 'email': 'test@example.com', 'password': 'testpassword'}
    rv_create = client.post('/users', json=new_user_data)
    assert rv_create.status_code == 201
    created_user = rv_create.get_json()
    assert created_user['name'] == new_user_data['name']
    user_id = created_user['id']

    # Get the user back
    rv_get = client.get(f'/user/{user_id}')
    assert rv_get.status_code == 200
    retrieved_user = rv_get.get_json()
    assert retrieved_user['id'] == user_id
    assert retrieved_user['name'] == new_user_data['name']
    assert 'password' not in retrieved_user # Ensure password hash is not returned