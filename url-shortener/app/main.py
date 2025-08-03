from flask import Flask, jsonify, request, redirect
from app.models import add_url, get_url_and_increment_clicks, get_stats
from app.utils import generate_short_code, is_valid_url

app = Flask(__name__)

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

# 1. Shorten URL Endpoint
@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "URL is required"}), 400

    if not is_valid_url(data['url']):
        return jsonify({"error": "Invalid URL provided"}), 400

    short_code = generate_short_code()
    add_url(short_code, data)

    return jsonify({
        "short_code": short_code,
        "short_url": request.host_url + short_code
    }), 201

# 2. Redirect Endpoint
@app.route('/<short_code>', methods=['GET'])
def redirect_to_url(short_code):
    original_url = get_url_and_increment_clicks(short_code)
    if original_url:
        return redirect(original_url, code=302)
    else:
        return jsonify({"error": "Short code not found"}), 404

# 3. Analytics Endpoint
@app.route('/api/stats/<short_code>', methods=['GET'])
def get_url_stats(short_code):
    stats = get_stats(short_code)
    if stats:
        return jsonify({
            "url": stats["original_url"],
            "clicks": stats["clicks"],
            "created_at": stats["created_at"]
        }), 200
    else:
        return jsonify({"error": "Short code not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)


