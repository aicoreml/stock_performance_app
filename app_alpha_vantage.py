from flask import Flask, render_template, jsonify
import pandas as pd
from datetime import datetime, timedelta
import random
import os
from alpha_vantage.timeseries import TimeSeries
import time

app = Flask(__name__)

# FAANG companies with their stock symbols
FAANG_COMPANIES = {
    'META': 'META',
    'AAPL': 'AAPL', 
    'AMZN': 'AMZN',
    'NFLX': 'NFLX',
    'GOOGL': 'GOOGL'
}

# Alpha Vantage API setup (you'll need to get a free API key from https://www.alphavantage.co/support/#api-key)
ALPHA_VANTAGE_API_KEY = os.environ.get('ALPHA_VANTAGE_API_KEY', 'demo')  # Use demo key for testing

def get_stock_data_alpha_vantage(symbols, max_retries=3):
    """Fetch stock data using Alpha Vantage API"""
    print(f"Fetching stock data for symbols: {symbols}")
    data = {}
    success_count = 0
    
    # Initialize Alpha Vantage client
    ts = TimeSeries(key=ALPHA_VANTAGE_API_KEY, output_format='pandas')
    
    for symbol in symbols:
        retries = 0
        while retries < max_retries:
            try:
                print(f"Fetching data for {symbol} (attempt {retries + 1})...")
                
                # Get daily data
                daily_data, meta_data = ts.get_daily(symbol=symbol, outputsize='compact')
                
                if not daily_data.empty:
                    # Sort by date (Alpha Vantage returns descending order)
                    daily_data = daily_data.sort_index()
                    
                    # Take last 30 days
                    daily_data = daily_data.tail(30)
                    
                    data[symbol] = {
                        'dates': daily_data.index.strftime('%Y-%m-%d').tolist(),
                        'prices': daily_data['4. close'].tolist(),
                        'volumes': daily_data['5. volume'].tolist(),
                        'open': daily_data['1. open'].tolist(),
                        'high': daily_data['2. high'].tolist(),
                        'low': daily_data['3. low'].tolist(),
                        'close': daily_data['4. close'].tolist()
                    }
                    print(f"Successfully fetched data for {symbol}: {len(data[symbol]['dates'])} data points")
                    success_count += 1
                    
                    # Wait to avoid rate limiting (Alpha Vantage free tier: 5 calls per minute)
                    time.sleep(12)
                    break
                else:
                    print(f"No data returned for {symbol}")
                    retries += 1
                    if retries < max_retries:
                        time.sleep(5)
            except Exception as e:
                print(f"Error fetching data for {symbol}: {e}")
                retries += 1
                if retries < max_retries:
                    print(f"Waiting before retry {retries + 1}...")
                    time.sleep(15)
    
    print(f"Successfully fetched data for {success_count} out of {len(symbols)} symbols")
    return data

def calculate_performance(data):
    """Calculate performance metrics for each stock"""
    print("Calculating performance metrics...")
    performance = {}
    company_names = {
        'META': 'Meta (Facebook)',
        'AAPL': 'Apple',
        'AMZN': 'Amazon',
        'NFLX': 'Netflix',
        'GOOGL': 'Google'
    }
    
    for symbol, stock_data in data.items():
        if stock_data.get('prices') and len(stock_data['prices']) > 0:
            start_price = stock_data['prices'][0]
            end_price = stock_data['prices'][-1]
            performance_change = ((end_price - start_price) / start_price) * 100
            
            performance[symbol] = {
                'start_price': float(start_price),
                'end_price': float(end_price),
                'performance': float(performance_change),
                'current_price': float(end_price),
                'company_name': company_names.get(symbol, symbol)
            }
            print(f"Performance for {symbol}: {performance_change:.2f}%")
    
    return performance

def generate_mock_data():
    """Generate mock stock data for testing"""
    print("Generating mock data...")
    data = {}
    base_date = datetime.now() - timedelta(days=30)
    
    # Use more realistic current prices for FAANG stocks
    realistic_prices = {
        'META': 750,  # Updated to match current price
        'AAPL': 190,
        'AMZN': 180,
        'NFLX': 650,
        'GOOGL': 170
    }
    
    for symbol in FAANG_COMPANIES.values():
        dates = []
        prices = []
        volumes = []
        
        # Generate 30 days of mock data
        current_price = realistic_prices.get(symbol, random.uniform(100, 500))
        for i in range(30):
            date = base_date + timedelta(days=i)
            dates.append(date.strftime('%Y-%m-%d'))
            
            # Random price movement (smaller movements for more realistic data)
            price_change = random.uniform(-10, 10)
            current_price += price_change
            prices.append(round(max(current_price, 1), 2))  # Ensure positive prices
            
            # Random volume
            volume = random.randint(1000000, 20000000)
            volumes.append(volume)
        
        data[symbol] = {
            'dates': dates,
            'prices': prices,
            'volumes': volumes,
            'open': [p + random.uniform(-2, 2) for p in prices],
            'high': [p + random.uniform(0, 5) for p in prices],
            'low': [max(p - random.uniform(0, 5), 1) for p in prices],
            'close': prices
        }
        print(f"Generated mock data for {symbol}: {len(dates)} data points")
    
    return data

@app.route('/')
def index():
    """Main page showing stock performance"""
    print("Serving index page")
    return render_template('index.html')

@app.route('/api/stock-data')
def stock_data():
    """API endpoint to get stock data and performance"""
    print("API: Fetching stock data...")
    try:
        # Try to get real stock data using Alpha Vantage
        if ALPHA_VANTAGE_API_KEY != 'demo':
            stock_data_dict = get_stock_data_alpha_vantage(FAANG_COMPANIES.values(), '30d')
        else:
            # Use demo key or no key, use mock data
            print("Using demo/mock data (no valid API key)")
            stock_data_dict = generate_mock_data()
        
        # If no data fetched, use mock data
        if not stock_data_dict:
            print("No real data fetched, using mock data")
            stock_data_dict = generate_mock_data()
        
        # Calculate performance
        performance = calculate_performance(stock_data_dict)
        
        result = {
            'performance': performance,
            'charts': stock_data_dict
        }
        
        print(f"API: Returning data for {len(stock_data_dict)} symbols")
        return jsonify(result)
    except Exception as e:
        print(f"API Error: {e}")
        # Fallback to mock data
        mock_data = generate_mock_data()
        performance = calculate_performance(mock_data)
        return jsonify({
            'performance': performance,
            'charts': mock_data,
            'error': str(e)
        })

@app.route('/api/stock-history/<symbol>')
def stock_history(symbol):
    """API endpoint to get detailed history for a specific stock"""
    print(f"API: Fetching history for {symbol}")
    try:
        if symbol not in FAANG_COMPANIES.values():
            return jsonify({'error': 'Invalid symbol'}), 400
            
        # Try to get real stock data using Alpha Vantage
        if ALPHA_VANTAGE_API_KEY != 'demo':
            ts = TimeSeries(key=ALPHA_VANTAGE_API_KEY, output_format='pandas')
            daily_data, meta_data = ts.get_daily(symbol=symbol, outputsize='compact')
            
            if not daily_data.empty:
                # Sort by date
                daily_data = daily_data.sort_index()
                # Take last 30 days
                daily_data = daily_data.tail(30)
                
                data = {
                    'dates': daily_data.index.strftime('%Y-%m-%d').tolist(),
                    'open': daily_data['1. open'].tolist(),
                    'high': daily_data['2. high'].tolist(),
                    'low': daily_data['3. low'].tolist(),
                    'close': daily_data['4. close'].tolist(),
                    'volume': daily_data['5. volume'].tolist()
                }
                print(f"API: Returning history data for {symbol}: {len(data['dates'])} points")
                return jsonify(data)
        
        # If all retries failed or using demo key, return mock data
        print(f"Returning mock data for {symbol}")
        mock_data = generate_mock_data()
        if symbol in mock_data:
            return jsonify(mock_data[symbol])
        else:
            return jsonify({'error': 'No data available'}), 404
            
    except Exception as e:
        print(f"API Error for {symbol}: {e}")
        # Fallback to mock data
        mock_data = generate_mock_data()
        if symbol in mock_data:
            return jsonify(mock_data[symbol])
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Flask application on port 5002...")
    print("Note: For real stock data, set ALPHA_VANTAGE_API_KEY environment variable")
    print("Get a free API key at: https://www.alphavantage.co/support/#api-key")
    app.run(host='0.0.0.0', debug=True, port=5002)