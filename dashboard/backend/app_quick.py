"""
Quick Flask API for submission (no heavy dependencies)
"""
from flask import Flask, jsonify
import json
from datetime import datetime

app = Flask(__name__)

# Load pre-computed results
with open('change_point_results.json', 'r') as f:
    results = json.load(f)

@app.route('/')
def index():
    return jsonify({
        'service': 'Brent Oil Analysis API',
        'version': '1.0',
        'status': 'running',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/v1/summary')
def summary():
    return jsonify(results['summary_stats'])

@app.route('/api/v1/change-points')
def get_change_points():
    return jsonify({
        'count': len(results['change_points']),
        'data': results['change_points']
    })

@app.route('/api/v1/impacts')
def get_impacts():
    return jsonify({
        'count': len(results['impacts']),
        'data': results['impacts']
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)