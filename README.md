# FAANG Stock Performance Tracker

A Flask web application for tracking and visualizing FAANG company stock performance over the last 30 days.

## Features

- Real-time stock data fetching using Yahoo Finance API
- Performance metrics for Meta (META), Apple (AAPL), Amazon (AMZN), Netflix (NFLX), and Google (GOOGL)
- Interactive charts using Plotly.js
- Combined price comparison chart
- Trading volume comparison chart
- Individual candlestick charts for each company
- Responsive web interface with Tailwind CSS

## Prerequisites

- Python 3.6 or higher
- pip (Python package installer)

## Installation

1. Clone or download this repository
2. Navigate to the project directory:
   ```
   cd stock_performance_app
   ```
3. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   ```
   On Windows:
   ```
   venv\Scripts\activate
   ```
   On macOS/Linux:
   ```
   source venv/bin/activate
   ```
4. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Run the Flask application:
   ```
   python app.py
   ```
2. Open your web browser and go to `http://127.0.0.1:5002`
3. View the stock performance charts and metrics!

## API Endpoints

- `GET /` - Main page
- `GET /api/stock-data` - Get all stock performance data and chart data
- `GET /api/stock-history/<symbol>` - Get detailed 30-day history for a specific stock

## Libraries Used

- Flask - Web framework
- yfinance - Yahoo Finance API wrapper
- pandas - Data manipulation
- Plotly - Interactive charting
- Tailwind CSS - Styling

## Project Structure

```
stock_performance_app/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Main HTML template
└── static/             # Static files (CSS, JS, images)
```

## License

This project is open source and available under the MIT License.