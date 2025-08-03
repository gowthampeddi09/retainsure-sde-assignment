import pytest
from app.main import app
from app.models import url_mappings

@pytest.fixture
def client():
    app.config['TESTING'] = True
    # Clear mappings before each test to ensure a clean state
    url_mappings.clear()
    with app.test_client() as client:
        yield client

def test_shorten_url_success(client):
    """Test successful URL shortening."""
    response = client.post('/api/shorten', json={'url': 'https://www.google.com'})
    assert response.status_code == 201
    json_data = response.get_json()
    assert 'short_code' in json_data
    assert len(json_data['short_code']) == 6

def test_shorten_invalid_url(client):
    """Test shortening an invalid URL returns a 400 error."""
    response = client.post('/api/shorten', json={'url': 'not-a-valid-url'})
    assert response.status_code == 400
    assert b'Invalid URL' in response.data

def test_redirect_success(client):
    """Test successful redirection to the original URL."""
    post_response = client.post('/api/shorten', json={'url': 'https://www.example.com'})
    short_code = post_response.get_json()['short_code']

    redirect_response = client.get(f'/{short_code}')
    assert redirect_response.status_code == 302
    assert redirect_response.headers['Location'] == 'https://www.example.com'

def test_redirect_not_found(client):
    """Test redirection for a non-existent short code returns 404."""
    response = client.get('/nonexistent')
    assert response.status_code == 404

def test_stats_and_clicks_tracking(client):
    """Test that analytics and click tracking work correctly."""
    url_to_test = 'https://www.wikipedia.org'
    post_response = client.post('/api/shorten', json={'url': url_to_test})
    short_code = post_response.get_json()['short_code']

    # Access the URL 3 times to increment the click counter
    client.get(f'/{short_code}')
    client.get(f'/{short_code}')
    client.get(f'/{short_code}')

    stats_response = client.get(f'/api/stats/{short_code}')
    assert stats_response.status_code == 200
    stats_data = stats_response.get_json()
    assert stats_data['url'] == url_to_test
    assert stats_data['clicks'] == 3
    assert 'created_at' in stats_data