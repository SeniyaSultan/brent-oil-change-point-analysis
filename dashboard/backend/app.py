"""
Flask Backend API for Brent Oil Dashboard
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Load data
try:
    oil_data = pd.read_csv('data/processed_data.csv')
    oil_data['Date'] = pd.to_datetime(oil_data['Date'])
    
    change_points = json.load(open('data/change_points.json', 'r'))
    events_data = pd.read_csv('data/events/geopolitical_events.csv')
    events_data['event_date'] = pd.to_datetime(events_data['event_date'])
    
    logger.info("Data loaded successfully")
except Exception as e:
    logger.error(f"Error loading data: {str(e)}")
    oil_data = pd.DataFrame()
    change_points = []
    events_data = pd.DataFrame()

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/v1/prices', methods=['GET'])
def get_prices():
    """Get historical oil prices"""
    try:
        # Get date range from query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        filtered_data = oil_data.copy()
        
        if start_date:
            filtered_data = filtered_data[filtered_data['Date'] >= pd.Timestamp(start_date)]
        if end_date:
            filtered_data = filtered_data[filtered_data['Date'] <= pd.Timestamp(end_date)]
        
        # Convert to list of dictionaries for JSON
        result = filtered_data.to_dict('records')
        
        return jsonify({
            'success': True,
            'count': len(result),
            'data': result[:1000]  # Limit for performance
        })
        
    except Exception as e:
        logger.error(f"Error in get_prices: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/change-points', methods=['GET'])
def get_change_points():
    """Get detected change points"""
    try:
        return jsonify({
            'success': True,
            'count': len(change_points.get('change_points', [])),
            'data': change_points.get('change_points', [])
        })
    except Exception as e:
        logger.error(f"Error in get_change_points: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/events', methods=['GET'])
def get_events():
    """Get geopolitical events"""
    try:
        event_type = request.args.get('type')
        
        filtered_events = events_data.copy()
        
        if event_type:
            filtered_events = filtered_events[filtered_events['type'] == event_type]
        
        result = filtered_events.to_dict('records')
        
        return jsonify({
            'success': True,
            'count': len(result),
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error in get_events: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/analysis/event-impact', methods=['GET'])
def get_event_impact():
    """Analyze impact of specific event"""
    try:
        event_id = request.args.get('event_id')
        window = int(request.args.get('window', 30))
        
        if not event_id:
            return jsonify({'success': False, 'error': 'event_id required'}), 400
        
        # Find event
        event = events_data[events_data['event_id'] == event_id].iloc[0]
        event_date = event['event_date']
        
        # Get prices around event
        start_date = event_date - pd.Timedelta(days=window)
        end_date = event_date + pd.Timedelta(days=window)
        
        window_data = oil_data[
            (oil_data['Date'] >= start_date) & 
            (oil_data['Date'] <= end_date)
        ].copy()
        
        # Calculate statistics
        before_data = window_data[window_data['Date'] < event_date]
        after_data = window_data[window_data['Date'] >= event_date]
        
        result = {
            'event': event.to_dict(),
            'window_size': window,
            'before_mean': float(before_data['Price'].mean()) if len(before_data) > 0 else None,
            'after_mean': float(after_data['Price'].mean()) if len(after_data) > 0 else None,
            'percent_change': None,
            'price_data': window_data.to_dict('records')
        }
        
        if result['before_mean'] and result['after_mean']:
            result['percent_change'] = (
                (result['after_mean'] - result['before_mean']) / result['before_mean']
            ) * 100
        
        return jsonify({'success': True, 'data': result})
        
    except Exception as e:
        logger.error(f"Error in get_event_impact: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/v1/analysis/volatility', methods=['GET'])
def get_volatility():
    """Calculate rolling volatility"""
    try:
        window = int(request.args.get('window', 30))
        
        # Calculate returns
        returns = np.log(oil_data['Price'] / oil_data['Price'].shift(1))
        
        # Calculate rolling volatility
        rolling_vol = returns.rolling(window=window).std() * np.sqrt(252)  # Annualized
        
        result = pd.DataFrame({
            'Date': oil_data['Date'],
            'Volatility': rolling_vol
        }).dropna().to_dict('records')
        
        return jsonify({
            'success': True,
            'window': window,
            'data': result[:1000]  # Limit for performance
        })
        
    except Exception as e:
        logger.error(f"Error in get_volatility: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)