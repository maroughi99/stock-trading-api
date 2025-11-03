import pandas as pd
import numpy as np
from datetime import datetime

class SignalGenerator:
    """Generate buy/sell signals based on technical indicators"""
    
    def __init__(self, df, indicators):
        """Initialize with price data and technical indicators"""
        self.df = df
        self.indicators = indicators
        self.close = df['Close'].values
        self.dates = df.index
    
    def generate_signals(self):
        """Generate buy/sell signals based on multiple technical indicators"""
        signals = []
        
        for i in range(len(self.close)):
            if i < 200:  # Need enough data for all indicators
                continue
            
            signal_score = 0
            reasons = []
            
            # 1. RSI Analysis (oversold/overbought)
            if pd.notna(self.indicators['rsi'][i]):
                rsi = self.indicators['rsi'][i]
                if rsi < 30:
                    signal_score += 2
                    reasons.append('RSI oversold')
                elif rsi < 40:
                    signal_score += 1
                    reasons.append('RSI low')
                elif rsi > 70:
                    signal_score -= 2
                    reasons.append('RSI overbought')
                elif rsi > 60:
                    signal_score -= 1
                    reasons.append('RSI high')
            
            # 2. MACD Crossover
            if i > 0 and pd.notna(self.indicators['macd'][i]) and pd.notna(self.indicators['macd_signal'][i]):
                macd_prev = self.indicators['macd'][i-1]
                signal_prev = self.indicators['macd_signal'][i-1]
                macd_curr = self.indicators['macd'][i]
                signal_curr = self.indicators['macd_signal'][i]
                
                # Bullish crossover
                if macd_prev < signal_prev and macd_curr > signal_curr:
                    signal_score += 3
                    reasons.append('MACD bullish crossover')
                # Bearish crossover
                elif macd_prev > signal_prev and macd_curr < signal_curr:
                    signal_score -= 3
                    reasons.append('MACD bearish crossover')
            
            # 3. Moving Average Analysis
            if pd.notna(self.indicators['sma_20'][i]) and pd.notna(self.indicators['sma_50'][i]):
                price = self.close[i]
                sma_20 = self.indicators['sma_20'][i]
                sma_50 = self.indicators['sma_50'][i]
                sma_200 = self.indicators['sma_200'][i] if pd.notna(self.indicators['sma_200'][i]) else None
                
                # Golden cross (20 crosses above 50)
                if i > 0 and pd.notna(self.indicators['sma_20'][i-1]) and pd.notna(self.indicators['sma_50'][i-1]):
                    if self.indicators['sma_20'][i-1] < self.indicators['sma_50'][i-1] and sma_20 > sma_50:
                        signal_score += 2
                        reasons.append('Golden cross (SMA 20/50)')
                    # Death cross
                    elif self.indicators['sma_20'][i-1] > self.indicators['sma_50'][i-1] and sma_20 < sma_50:
                        signal_score -= 2
                        reasons.append('Death cross (SMA 20/50)')
                
                # Price above/below moving averages
                if price > sma_20 > sma_50:
                    signal_score += 1
                    reasons.append('Price above MAs (bullish trend)')
                elif price < sma_20 < sma_50:
                    signal_score -= 1
                    reasons.append('Price below MAs (bearish trend)')
                
                # 200-day MA trend
                if sma_200 and price > sma_200:
                    signal_score += 1
                elif sma_200 and price < sma_200:
                    signal_score -= 1
            
            # 4. Bollinger Bands
            if pd.notna(self.indicators['bb_upper'][i]) and pd.notna(self.indicators['bb_lower'][i]):
                price = self.close[i]
                bb_upper = self.indicators['bb_upper'][i]
                bb_lower = self.indicators['bb_lower'][i]
                bb_middle = self.indicators['bb_middle'][i]
                
                # Price touching lower band (potential buy)
                if price <= bb_lower:
                    signal_score += 2
                    reasons.append('Price at lower Bollinger Band')
                # Price touching upper band (potential sell)
                elif price >= bb_upper:
                    signal_score -= 2
                    reasons.append('Price at upper Bollinger Band')
                # Bollinger squeeze (low volatility)
                elif (bb_upper - bb_lower) / bb_middle < 0.05:
                    reasons.append('Bollinger squeeze (low volatility)')
            
            # 5. Stochastic Oscillator
            if pd.notna(self.indicators['stoch_k'][i]) and pd.notna(self.indicators['stoch_d'][i]):
                stoch_k = self.indicators['stoch_k'][i]
                stoch_d = self.indicators['stoch_d'][i]
                
                # Oversold
                if stoch_k < 20 and stoch_d < 20:
                    signal_score += 1
                    reasons.append('Stochastic oversold')
                # Overbought
                elif stoch_k > 80 and stoch_d > 80:
                    signal_score -= 1
                    reasons.append('Stochastic overbought')
                
                # Bullish crossover
                if i > 0 and pd.notna(self.indicators['stoch_k'][i-1]):
                    if self.indicators['stoch_k'][i-1] < self.indicators['stoch_d'][i-1] and stoch_k > stoch_d:
                        signal_score += 1
                    elif self.indicators['stoch_k'][i-1] > self.indicators['stoch_d'][i-1] and stoch_k < stoch_d:
                        signal_score -= 1
            
            # 6. Volume Analysis
            if pd.notna(self.indicators['volume_ratio'][i]):
                vol_ratio = self.indicators['volume_ratio'][i]
                
                # High volume with price increase
                if i > 0 and vol_ratio > 1.5:
                    price_change = (self.close[i] - self.close[i-1]) / self.close[i-1]
                    if price_change > 0.02:
                        signal_score += 1
                        reasons.append('High volume on price increase')
                    elif price_change < -0.02:
                        signal_score -= 1
                        reasons.append('High volume on price decrease')
            
            # 7. ADX (Trend Strength)
            if pd.notna(self.indicators['adx'][i]):
                adx = self.indicators['adx'][i]
                plus_di = self.indicators['plus_di'][i]
                minus_di = self.indicators['minus_di'][i]
                
                # Strong trend
                if adx > 25:
                    if plus_di > minus_di:
                        signal_score += 1
                        reasons.append('Strong uptrend (ADX)')
                    else:
                        signal_score -= 1
                        reasons.append('Strong downtrend (ADX)')
            
            # Generate signal based on score
            if signal_score >= 5:
                signals.append({
                    'date': self.dates[i].strftime('%Y-%m-%d %H:%M:%S'),
                    'type': 'STRONG_BUY',
                    'strength': min(signal_score, 10),
                    'price': float(self.close[i]),
                    'reasons': reasons
                })
            elif signal_score >= 3:
                signals.append({
                    'date': self.dates[i].strftime('%Y-%m-%d %H:%M:%S'),
                    'type': 'BUY',
                    'strength': signal_score,
                    'price': float(self.close[i]),
                    'reasons': reasons
                })
            elif signal_score <= -5:
                signals.append({
                    'date': self.dates[i].strftime('%Y-%m-%d %H:%M:%S'),
                    'type': 'STRONG_SELL',
                    'strength': max(signal_score, -10),
                    'price': float(self.close[i]),
                    'reasons': reasons
                })
            elif signal_score <= -3:
                signals.append({
                    'date': self.dates[i].strftime('%Y-%m-%d %H:%M:%S'),
                    'type': 'SELL',
                    'strength': signal_score,
                    'price': float(self.close[i]),
                    'reasons': reasons
                })
        
        return signals
    
    def get_current_recommendation(self):
        """Get the current buy/sell recommendation with detailed analysis"""
        i = len(self.close) - 1
        
        signal_score = 0
        bullish_signals = []
        bearish_signals = []
        neutral_signals = []
        
        # Analyze each indicator
        
        # RSI
        if pd.notna(self.indicators['rsi'][i]):
            rsi = self.indicators['rsi'][i]
            if rsi < 30:
                signal_score += 2
                bullish_signals.append(f'RSI is oversold ({rsi:.1f})')
            elif rsi < 40:
                signal_score += 1
                bullish_signals.append(f'RSI is low ({rsi:.1f})')
            elif rsi > 70:
                signal_score -= 2
                bearish_signals.append(f'RSI is overbought ({rsi:.1f})')
            elif rsi > 60:
                signal_score -= 1
                bearish_signals.append(f'RSI is high ({rsi:.1f})')
            else:
                neutral_signals.append(f'RSI is neutral ({rsi:.1f})')
        
        # MACD
        if pd.notna(self.indicators['macd'][i]) and pd.notna(self.indicators['macd_signal'][i]):
            macd = self.indicators['macd'][i]
            signal = self.indicators['macd_signal'][i]
            
            if macd > signal:
                signal_score += 1
                bullish_signals.append('MACD above signal line')
            else:
                signal_score -= 1
                bearish_signals.append('MACD below signal line')
            
            # Check for recent crossover
            if i > 0 and pd.notna(self.indicators['macd'][i-1]):
                if self.indicators['macd'][i-1] < self.indicators['macd_signal'][i-1] and macd > signal:
                    signal_score += 2
                    bullish_signals.append('MACD bullish crossover')
                elif self.indicators['macd'][i-1] > self.indicators['macd_signal'][i-1] and macd < signal:
                    signal_score -= 2
                    bearish_signals.append('MACD bearish crossover')
        
        # Moving Averages
        if pd.notna(self.indicators['sma_20'][i]) and pd.notna(self.indicators['sma_50'][i]):
            price = self.close[i]
            sma_20 = self.indicators['sma_20'][i]
            sma_50 = self.indicators['sma_50'][i]
            sma_200 = self.indicators['sma_200'][i] if pd.notna(self.indicators['sma_200'][i]) else None
            
            if price > sma_20 > sma_50:
                signal_score += 2
                bullish_signals.append('Price above 20-day and 50-day MAs')
            elif price < sma_20 < sma_50:
                signal_score -= 2
                bearish_signals.append('Price below 20-day and 50-day MAs')
            
            if sma_200:
                if price > sma_200:
                    signal_score += 1
                    bullish_signals.append('Price above 200-day MA (long-term uptrend)')
                else:
                    signal_score -= 1
                    bearish_signals.append('Price below 200-day MA (long-term downtrend)')
        
        # Bollinger Bands
        if pd.notna(self.indicators['bb_upper'][i]) and pd.notna(self.indicators['bb_lower'][i]):
            price = self.close[i]
            bb_upper = self.indicators['bb_upper'][i]
            bb_lower = self.indicators['bb_lower'][i]
            bb_middle = self.indicators['bb_middle'][i]
            
            if price <= bb_lower:
                signal_score += 2
                bullish_signals.append('Price at lower Bollinger Band (oversold)')
            elif price >= bb_upper:
                signal_score -= 2
                bearish_signals.append('Price at upper Bollinger Band (overbought)')
            elif abs(price - bb_middle) / bb_middle < 0.01:
                neutral_signals.append('Price near Bollinger middle band')
        
        # Stochastic
        if pd.notna(self.indicators['stoch_k'][i]):
            stoch_k = self.indicators['stoch_k'][i]
            if stoch_k < 20:
                signal_score += 1
                bullish_signals.append(f'Stochastic oversold ({stoch_k:.1f})')
            elif stoch_k > 80:
                signal_score -= 1
                bearish_signals.append(f'Stochastic overbought ({stoch_k:.1f})')
        
        # ADX Trend Strength
        if pd.notna(self.indicators['adx'][i]):
            adx = self.indicators['adx'][i]
            plus_di = self.indicators['plus_di'][i]
            minus_di = self.indicators['minus_di'][i]
            
            if adx > 25:
                if plus_di > minus_di:
                    signal_score += 1
                    bullish_signals.append(f'Strong uptrend (ADX: {adx:.1f})')
                else:
                    signal_score -= 1
                    bearish_signals.append(f'Strong downtrend (ADX: {adx:.1f})')
            else:
                neutral_signals.append(f'Weak trend (ADX: {adx:.1f})')
        
        # Volume
        if pd.notna(self.indicators['volume_ratio'][i]):
            vol_ratio = self.indicators['volume_ratio'][i]
            if vol_ratio > 1.5:
                neutral_signals.append(f'High volume ({vol_ratio:.1f}x average)')
            elif vol_ratio < 0.5:
                neutral_signals.append(f'Low volume ({vol_ratio:.1f}x average)')
        
        # Determine recommendation
        if signal_score >= 6:
            recommendation = 'STRONG_BUY'
            action = 'Strong Buy'
            confidence = min(90, 60 + signal_score * 3)
        elif signal_score >= 3:
            recommendation = 'BUY'
            action = 'Buy'
            confidence = min(80, 50 + signal_score * 5)
        elif signal_score <= -6:
            recommendation = 'STRONG_SELL'
            action = 'Strong Sell'
            confidence = min(90, 60 + abs(signal_score) * 3)
        elif signal_score <= -3:
            recommendation = 'SELL'
            action = 'Sell'
            confidence = min(80, 50 + abs(signal_score) * 5)
        else:
            recommendation = 'HOLD'
            action = 'Hold'
            confidence = 50
        
        return {
            'action': action,
            'type': recommendation,
            'score': signal_score,
            'confidence': confidence,
            'bullishSignals': bullish_signals,
            'bearishSignals': bearish_signals,
            'neutralSignals': neutral_signals,
            'summary': self._generate_summary(action, signal_score, bullish_signals, bearish_signals)
        }
    
    def _generate_summary(self, action, score, bullish, bearish):
        """Generate a human-readable summary"""
        if action == 'Strong Buy':
            return f'Multiple strong bullish indicators suggest this is an excellent buying opportunity. {len(bullish)} positive signals detected.'
        elif action == 'Buy':
            return f'Technical indicators are showing bullish momentum. {len(bullish)} positive signals outweigh {len(bearish)} negative signals.'
        elif action == 'Strong Sell':
            return f'Multiple strong bearish indicators suggest this is a good time to sell. {len(bearish)} negative signals detected.'
        elif action == 'Sell':
            return f'Technical indicators are showing bearish momentum. {len(bearish)} negative signals outweigh {len(bullish)} positive signals.'
        else:
            return 'Mixed signals. Consider waiting for a clearer trend before making a decision.'
