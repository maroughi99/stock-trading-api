from flask import Flask, jsonify, request
from flask_cors import CORS
import yfinance as yf
from datetime import datetime, timedelta
import pandas as pd
from technical_analysis import TechnicalAnalyzer
from signal_generator import SignalGenerator
import os

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({
        'status': 'running',
        'message': 'Stock Trading API is running',
        'endpoints': {
            '/api/stock/<symbol>': 'Get stock analysis',
            '/health': 'Health check'
        }
    })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200

@app.route('/api/stock/<symbol>', methods=['GET'])
def get_stock_data(symbol):
    """Get stock data with technical indicators and buy/sell signals"""
    print(f"\n==> Request received for symbol: {symbol}")
    try:
        period = request.args.get('period', '6mo')
        interval = request.args.get('interval', '1d')
        print(f"    Period: {period}, Interval: {interval}")
        
        # Fetch stock data
        stock = yf.Ticker(symbol)
        hist = stock.history(period=period, interval=interval)
        
        if hist.empty:
            return jsonify({'error': 'No data found for symbol'}), 404
        
        # Get stock info
        info = stock.info
        
        # Calculate technical indicators
        analyzer = TechnicalAnalyzer(hist)
        indicators = analyzer.calculate_all_indicators()
        
        # Generate buy/sell signals
        signal_gen = SignalGenerator(hist, indicators)
        signals = signal_gen.generate_signals()
        current_signal = signal_gen.get_current_recommendation()
        
        # Prepare response
        data = {
            'symbol': symbol,
            'name': info.get('longName', symbol),
            'currentPrice': float(hist['Close'].iloc[-1]),
            'previousClose': float(hist['Close'].iloc[-2]) if len(hist) > 1 else None,
            'change': float(hist['Close'].iloc[-1] - hist['Close'].iloc[-2]) if len(hist) > 1 else 0,
            'changePercent': float((hist['Close'].iloc[-1] - hist['Close'].iloc[-2]) / hist['Close'].iloc[-2] * 100) if len(hist) > 1 else 0,
            'volume': int(hist['Volume'].iloc[-1]),
            'marketCap': info.get('marketCap'),
            'fiftyTwoWeekHigh': info.get('fiftyTwoWeekHigh'),
            'fiftyTwoWeekLow': info.get('fiftyTwoWeekLow'),
            'recommendation': current_signal,
            'historicalData': prepare_chart_data(hist, indicators, signals),
            'indicators': get_latest_indicators(indicators),
            'signals': signals[-10:] if len(signals) > 0 else []
        }
        
        return jsonify(data)
    
    except Exception as e:
        if "Too Many Requests" in str(e):
            return jsonify({'error': 'Too Many Requests. Rate limited.'}), 429
        return jsonify({'error': str(e)}), 500

@app.route('/api/search/<query>', methods=['GET'])
def search_stocks(query):
    """Search for stock symbols"""
    try:
        # Simple search using yfinance
        ticker = yf.Ticker(query.upper())
        info = ticker.info
        
        if 'symbol' in info:
            return jsonify({
                'results': [{
                    'symbol': info.get('symbol', query.upper()),
                    'name': info.get('longName', info.get('shortName', 'Unknown')),
                    'type': info.get('quoteType', 'EQUITY')
                }]
            })
        else:
            return jsonify({'results': []})
    
    except Exception as e:
        return jsonify({'results': []})

@app.route('/api/watchlist', methods=['GET'])
def get_watchlist():
    """Get quick overview of multiple stocks"""
    symbols = request.args.get('symbols', '').split(',')
    
    if not symbols or symbols == ['']:
        return jsonify({'stocks': []})
    
    results = []
    for symbol in symbols:
        try:
            stock = yf.Ticker(symbol.strip())
            hist = stock.history(period='5d')
            
            if not hist.empty:
                current_price = float(hist['Close'].iloc[-1])
                prev_price = float(hist['Close'].iloc[-2]) if len(hist) > 1 else current_price
                
                # Quick analysis
                analyzer = TechnicalAnalyzer(hist)
                indicators = analyzer.calculate_all_indicators()
                signal_gen = SignalGenerator(hist, indicators)
                recommendation = signal_gen.get_current_recommendation()
                
                results.append({
                    'symbol': symbol.strip().upper(),
                    'price': current_price,
                    'change': current_price - prev_price,
                    'changePercent': (current_price - prev_price) / prev_price * 100,
                    'recommendation': recommendation
                })
        except:
            continue
    
    return jsonify({'stocks': results})

def prepare_chart_data(hist, indicators, signals):
    """Prepare data for charting"""
    data = []
    
    for i, (index, row) in enumerate(hist.iterrows()):
        point = {
            'date': index.strftime('%Y-%m-%d %H:%M:%S'),
            'open': float(row['Open']),
            'high': float(row['High']),
            'low': float(row['Low']),
            'close': float(row['Close']),
            'volume': int(row['Volume'])
        }
        
        # Add indicators if available
        if 'sma_20' in indicators and i < len(indicators['sma_20']):
            point['sma20'] = float(indicators['sma_20'][i]) if pd.notna(indicators['sma_20'][i]) else None
        
        if 'sma_50' in indicators and i < len(indicators['sma_50']):
            point['sma50'] = float(indicators['sma_50'][i]) if pd.notna(indicators['sma_50'][i]) else None
        
        if 'ema_12' in indicators and i < len(indicators['ema_12']):
            point['ema12'] = float(indicators['ema_12'][i]) if pd.notna(indicators['ema_12'][i]) else None
        
        if 'bb_upper' in indicators and i < len(indicators['bb_upper']):
            point['bbUpper'] = float(indicators['bb_upper'][i]) if pd.notna(indicators['bb_upper'][i]) else None
            point['bbMiddle'] = float(indicators['bb_middle'][i]) if pd.notna(indicators['bb_middle'][i]) else None
            point['bbLower'] = float(indicators['bb_lower'][i]) if pd.notna(indicators['bb_lower'][i]) else None
        
        if 'rsi' in indicators and i < len(indicators['rsi']):
            point['rsi'] = float(indicators['rsi'][i]) if pd.notna(indicators['rsi'][i]) else None
        
        if 'macd' in indicators and i < len(indicators['macd']):
            point['macd'] = float(indicators['macd'][i]) if pd.notna(indicators['macd'][i]) else None
            point['macdSignal'] = float(indicators['macd_signal'][i]) if pd.notna(indicators['macd_signal'][i]) else None
            point['macdHist'] = float(indicators['macd_hist'][i]) if pd.notna(indicators['macd_hist'][i]) else None
        
        # Add buy/sell signals
        for signal in signals:
            if signal['date'] == point['date']:
                point['signal'] = signal['type']
                point['signalStrength'] = signal['strength']
                break
        
        data.append(point)
    
    return data

def get_latest_indicators(indicators):
    """Get the most recent values of all indicators"""
    latest = {}
    
    for key, values in indicators.items():
        if len(values) > 0 and pd.notna(values[-1]):
            latest[key] = float(values[-1])
    
    return latest

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, port=port, host='0.0.0.0', threaded=True)
