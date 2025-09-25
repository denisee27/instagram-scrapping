from flask import Flask, jsonify, request
from scrapping_ig import run_scraping, load_cookies, save_cookies
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "status": "success",
        "message": "Instagram Scraping API is running",
    })

@app.route('/api/status', methods=['GET'])
def api_status():
    cookie_status = os.path.exists('ig_cookies.pkl')
    
    return jsonify({
        "status": "success",
        "api_status": "running",
        "cookies_available": cookie_status,
    })

@app.route('/api/instagram', methods=['GET'])
def get_instagram_data():
    target_url = request.args.get('url', None)
    if not os.path.exists('ig_cookies.pkl'):
        return jsonify({
            "status": "error",
            "message": "Instagram cookies not found. Please run the script manually first to login and save cookies."
        }), 400
    
    result = run_scraping(target_url)
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)