import pandas as pd
import numpy as np

class TechnicalAnalyzer:
    """Calculate technical indicators for stock analysis"""
    
    def __init__(self, df):
        """Initialize with historical price data DataFrame"""
        self.df = df.copy()
        self.close = df['Close'].values
        self.high = df['High'].values
        self.low = df['Low'].values
        self.volume = df['Volume'].values
    
    def calculate_all_indicators(self):
        """Calculate all technical indicators"""
        indicators = {}
        
        # Moving Averages
        indicators['sma_20'] = self.sma(20)
        indicators['sma_50'] = self.sma(50)
        indicators['sma_200'] = self.sma(200)
        indicators['ema_12'] = self.ema(12)
        indicators['ema_26'] = self.ema(26)
        
        # Bollinger Bands
        bb = self.bollinger_bands(20, 2)
        indicators['bb_upper'] = bb['upper']
        indicators['bb_middle'] = bb['middle']
        indicators['bb_lower'] = bb['lower']
        
        # RSI
        indicators['rsi'] = self.rsi(14)
        
        # MACD
        macd = self.macd(12, 26, 9)
        indicators['macd'] = macd['macd']
        indicators['macd_signal'] = macd['signal']
        indicators['macd_hist'] = macd['histogram']
        
        # Stochastic Oscillator
        stoch = self.stochastic(14, 3)
        indicators['stoch_k'] = stoch['k']
        indicators['stoch_d'] = stoch['d']
        
        # ATR (Average True Range)
        indicators['atr'] = self.atr(14)
        
        # Volume indicators
        indicators['volume_sma'] = self.volume_sma(20)
        indicators['volume_ratio'] = self.volume_ratio(20)
        
        # ADX (Average Directional Index)
        adx = self.adx(14)
        indicators['adx'] = adx['adx']
        indicators['plus_di'] = adx['plus_di']
        indicators['minus_di'] = adx['minus_di']
        
        # OBV (On-Balance Volume)
        indicators['obv'] = self.obv()
        
        return indicators
    
    def sma(self, period):
        """Simple Moving Average"""
        return pd.Series(self.close).rolling(window=period).mean().values
    
    def ema(self, period):
        """Exponential Moving Average"""
        return pd.Series(self.close).ewm(span=period, adjust=False).mean().values
    
    def bollinger_bands(self, period=20, std_dev=2):
        """Bollinger Bands"""
        sma = pd.Series(self.close).rolling(window=period).mean()
        std = pd.Series(self.close).rolling(window=period).std()
        
        return {
            'upper': (sma + (std * std_dev)).values,
            'middle': sma.values,
            'lower': (sma - (std * std_dev)).values
        }
    
    def rsi(self, period=14):
        """Relative Strength Index"""
        deltas = pd.Series(self.close).diff()
        gain = (deltas.where(deltas > 0, 0)).rolling(window=period).mean()
        loss = (-deltas.where(deltas < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.values
    
    def macd(self, fast=12, slow=26, signal=9):
        """MACD (Moving Average Convergence Divergence)"""
        ema_fast = pd.Series(self.close).ewm(span=fast, adjust=False).mean()
        ema_slow = pd.Series(self.close).ewm(span=slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line.values,
            'signal': signal_line.values,
            'histogram': histogram.values
        }
    
    def stochastic(self, period=14, smooth_k=3):
        """Stochastic Oscillator"""
        low_min = pd.Series(self.low).rolling(window=period).min()
        high_max = pd.Series(self.high).rolling(window=period).max()
        
        k = 100 * (pd.Series(self.close) - low_min) / (high_max - low_min)
        k = k.rolling(window=smooth_k).mean()
        d = k.rolling(window=3).mean()
        
        return {
            'k': k.values,
            'd': d.values
        }
    
    def atr(self, period=14):
        """Average True Range"""
        high_low = pd.Series(self.high) - pd.Series(self.low)
        high_close = np.abs(pd.Series(self.high) - pd.Series(self.close).shift())
        low_close = np.abs(pd.Series(self.low) - pd.Series(self.close).shift())
        
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr.values
    
    def volume_sma(self, period=20):
        """Volume Simple Moving Average"""
        return pd.Series(self.volume).rolling(window=period).mean().values
    
    def volume_ratio(self, period=20):
        """Volume Ratio (current volume / average volume)"""
        vol_sma = pd.Series(self.volume).rolling(window=period).mean()
        ratio = pd.Series(self.volume) / vol_sma
        return ratio.values
    
    def adx(self, period=14):
        """Average Directional Index"""
        high_series = pd.Series(self.high)
        low_series = pd.Series(self.low)
        close_series = pd.Series(self.close)
        
        # Calculate directional movement
        plus_dm = high_series.diff()
        minus_dm = -low_series.diff()
        
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        
        # Calculate True Range
        tr1 = high_series - low_series
        tr2 = abs(high_series - close_series.shift())
        tr3 = abs(low_series - close_series.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate smoothed directional indicators
        atr = tr.rolling(window=period).mean()
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        
        # Calculate ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return {
            'adx': adx.values,
            'plus_di': plus_di.values,
            'minus_di': minus_di.values
        }
    
    def obv(self):
        """On-Balance Volume"""
        obv = pd.Series(index=range(len(self.close)), dtype=float)
        obv.iloc[0] = self.volume[0]
        
        for i in range(1, len(self.close)):
            if self.close[i] > self.close[i-1]:
                obv.iloc[i] = obv.iloc[i-1] + self.volume[i]
            elif self.close[i] < self.close[i-1]:
                obv.iloc[i] = obv.iloc[i-1] - self.volume[i]
            else:
                obv.iloc[i] = obv.iloc[i-1]
        
        return obv.values
