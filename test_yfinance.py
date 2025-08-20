import yfinance as yf
import pandas as pd
from datetime import datetime

print("Testing yfinance connection...")

# Test with META stock
try:
    print("Fetching META stock data...")
    meta = yf.Ticker("META")
    hist = meta.history(period="30d")
    
    if not hist.empty:
        print(f"META data fetched successfully!")
        print(f"Latest price: ${hist['Close'].iloc[-1]:.2f}")
        print(f"Date range: {hist.index[0].strftime('%Y-%m-%d')} to {hist.index[-1].strftime('%Y-%m-%d')}")
        print(f"Number of data points: {len(hist)}")
        print("\nLast 5 days:")
        print(hist[['Open', 'High', 'Low', 'Close', 'Volume']].tail())
    else:
        print("No data returned for META")
        
except Exception as e:
    print(f"Error fetching META data: {e}")

# Test all FAANG stocks
faang_stocks = ['META', 'AAPL', 'AMZN', 'NFLX', 'GOOGL']
print(f"\nTesting all FAANG stocks...")

for symbol in faang_stocks:
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        hist = ticker.history(period="1d")
        if not hist.empty:
            current_price = hist['Close'].iloc[-1]
            print(f"{symbol}: ${current_price:.2f}")
        else:
            print(f"{symbol}: No data available")
    except Exception as e:
        print(f"{symbol}: Error - {e}")