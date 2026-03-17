import os
import time
import requests
import json
from datetime import datetime, timedelta, timezone
from collections import deque
from src.clob_client import PolymarketCLOB
from py_clob_client.clob_types import BalanceAllowanceParams, AssetType

def get_wib_now():
    return (datetime.now(timezone.utc) + timedelta(hours=7)).strftime('%H:%M:%S')

class HighSpeedScalper:

    def __init__(self, momentum_threshold=0.0004, budget_usd=1.0, price_limit=0.55, market_query="Bitcoin Up or Down"):
        self.clob = PolymarketCLOB()
        self.threshold = momentum_threshold
        self.budget = budget_usd
        self.limit = price_limit
        self.market_query = market_query
        self.persistence_file = 'data/last_trade.json'
        os.makedirs('data', exist_ok=True)
        self.persistence_data = self.load_persistence()
        self.last_trade_window = self.persistence_data.get('window_start', 0)
        self.active_market_title = None
        self.active_market_tokens = None
        self.active_condition_id = None
        self.current_window_start = 0
        self.trade_executed_in_window = False
        self.last_analysis_time = 0

    def load_persistence(self):
        try:
            if os.path.exists(self.persistence_file):
                with open(self.persistence_file, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def save_persistence(self, window_start, trade_details=None):
        try:
            self.persistence_data['window_start'] = window_start
            if trade_details:
                pending = self.persistence_data.get('pending_settlements', [])
                pending.append(trade_details)
                self.persistence_data['pending_settlements'] = pending
            
            import tempfile
            with tempfile.NamedTemporaryFile('w', delete=False) as tf:
                json.dump(self.persistence_data, tf, indent=2)
            os.replace(tf.name, self.persistence_file)
        except Exception as e:
            print(f"[{get_wib_now()}] Error saving persistence: {e}")

    def check_balance(self):
        try:
            params = BalanceAllowanceParams(asset_type=AssetType.COLLATERAL)
            balance_info = self.clob.client.get_balance_allowance(params=params)
            return int(balance_info.get('balance', 0)) / 1000000
        except Exception:
            return 0.0

    def get_market_data(self):
        try:
            ticker_r = requests.get('https://api.exchange.coinbase.com/products/BTC-USD/ticker', timeout=2)
            price = float(ticker_r.json()['price'])
            candle_r = requests.get('https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=60', timeout=2)
            candles = candle_r.json()
            return (price, candles)
        except Exception:
            return (None, None)

    def analyze_price_action(self, candles):
        if not candles or len(candles) < 21:
            return (None, 'Data Loading')
        c = candles[1]
        o, cl, h, l = (float(c[3]), float(c[4]), float(c[2]), float(c[1]))
        body = abs(cl - o)
        tr = h - l
        u_wick = h - max(o, cl)
        l_wick = min(o, cl) - l
        spike_val = o * self.threshold
        is_spike = tr >= spike_val
        highs_20 = [float(can[2]) for can in candles[1:21]]
        lows_20 = [float(can[1]) for can in candles[1:21]]
        res, sup = (max(highs_20), min(lows_20))
        prev_c = candles[2]
        p_o, p_h, p_l, p_cl = (float(prev_c[3]), float(prev_c[2]), float(prev_c[1]), float(prev_c[4]))
        if p_h - p_l >= p_o * self.threshold:
            if p_cl < p_o and cl > o:
                return ('UP', 'Reversal confirmed')
            if p_cl > p_o and cl < o:
                return ('DOWN', 'Reversal confirmed')
            return (None, 'Waiting reversal confirmation')
        if cl >= res * 0.9998 and is_spike:
            return ('DOWN', 'Resistance rejection')
        if cl <= sup * 1.0002 and is_spike:
            return ('UP', 'Support rejection')
        if is_spike:
            return (None, 'Spike trap avoided')
        if body > 0:
            if u_wick > body * 1.5:
                return ('DOWN', 'Bearish wick rejection')
            if l_wick > body * 1.5:
                return ('UP', 'Bullish wick rejection')
        if tr > 0 and body > tr * 0.75:
            return ('UP' if cl > o else 'DOWN', 'Strong trend momentum')
        return (None, 'Scanning patterns')

    def check_settlements(self):
        pending = self.persistence_data.get('pending_settlements', [])
        if not pending:
            return
        still_pending = []
        for trade in pending:
            try:
                res = requests.get(f"https://gamma-api.polymarket.com/markets?condition_id={trade['condition_id']}", timeout=5).json()
                if res and res[0].get('resolved'):
                    prices, outcomes = (json.loads(res[0]['outcomePrices']), json.loads(res[0]['outcomes']))
                    w_idx = next((i for i, p in enumerate(prices) if float(p) >= 0.99), -1)
                    if w_idx != -1:
                        w_out = outcomes[w_idx].lower()
                        is_win = trade['signal'].lower() == 'up' and any((x in w_out for x in ['up', 'above', 'yes'])) or (trade['signal'].lower() == 'down' and any((x in w_out for x in ['down', 'below', 'no'])))
                        status = '🟢 WIN' if is_win else '🔴 LOSE'
                        entry_val = trade['shares'] * trade['entry_price_clob']
                        pnl = trade['shares'] * 1.0 - entry_val if is_win else -entry_val
                        print(f"\n[{get_wib_now()}] 🏁 MARKET CLOSED: {trade['title']}")
                        print(f"      Result: {status} | PnL: {('+' if pnl > 0 else '')}{pnl:.2f} USDC")
                    else:
                        still_pending.append(trade)
                else:
                    still_pending.append(trade)
            except Exception:
                still_pending.append(trade)
        self.persistence_data['pending_settlements'] = still_pending
        self.save_persistence(self.last_trade_window)

    def update_target_market(self):
        current_unix = int(time.time())
        start_window = current_unix - current_unix % 300
        if start_window != self.current_window_start:
            self.current_window_start = start_window
            self.trade_executed_in_window = start_window <= self.last_trade_window
            self.active_market_tokens = None
            self.check_settlements()
            try:
                from urllib.parse import quote
                safe_query = quote(self.market_query)
                res = requests.get(f'https://gamma-api.polymarket.com/events?limit=5&query={safe_query}&active=true', timeout=5).json()
                if res:
                    event = res[0]
                    self.active_market_title = event['title']
                    self.active_condition_id = event['markets'][0]['conditionId']
                    m_data = self.clob.client.get_market(self.active_condition_id)
                    new_tokens = {}
                    for t in m_data['tokens']:
                        out = t['outcome'].lower()
                        if any((x in out for x in ['up', 'above', 'yes'])):
                            new_tokens['up'] = t['token_id']
                        elif any((x in out for x in ['down', 'below', 'no'])):
                            new_tokens['down'] = t['token_id']
                    self.active_market_tokens = new_tokens
                    if not self.trade_executed_in_window:
                        print(f'\n[{get_wib_now()}] [NEW-TARGET] {self.active_market_title}')
            except Exception as e:
                print(f"[{get_wib_now()}] Error updating market: {e}")

    def start_monitoring(self, interval=2):
        print(f'🚀 CANINE-ELITE v2.7 (Real-Time Precision)')
        print(f'Query: {self.market_query} | Budget: ${self.budget} | Limit: ${self.limit}')
        while True:
            self.update_target_market()
            price, candles = self.get_market_data()
            if candles:
                signal, reason = self.analyze_price_action(candles)
                if signal and (not self.trade_executed_in_window):
                    balance = self.check_balance()
                    if balance >= self.budget:
                        print(f'\n[{get_wib_now()}] ⚡ SIGNAL VALID: {signal} ({reason})')
                        self.trade_executed_in_window = True
                        success, clob_p, shares = self.execute_trade(signal)
                        if success:
                            self.last_trade_window = self.current_window_start
                            self.save_persistence(self.current_window_start, {'window_start': self.current_window_start, 'condition_id': self.active_condition_id, 'title': self.active_market_title, 'signal': signal, 'entry_price_clob': clob_p, 'shares': shares})
                            print(f'[{get_wib_now()}] ✅ Order Filled: {shares:.2f} shares @ {clob_p}')
                    else:
                        print(f'\n[{get_wib_now()}] ⚠️ Low Balance: {balance:.2f} USDC')
                        self.trade_executed_in_window = True
                status = 'WAITING' if not self.trade_executed_in_window else 'FINISHED'
                print(f'BTC: ${price:.2f} | Pattern: {reason[:15]}... | Mode: {status}           ', end='\r')
            time.sleep(interval)

    def execute_trade(self, signal):
        if not self.active_market_tokens:
            return (False, 0, 0)
        token_id = self.active_market_tokens.get('up' if signal == 'UP' else 'down')
        if not token_id:
            return (False, 0, 0)
        try:
            orderbook = self.clob.get_market_book(token_id)
            market_p = float(orderbook.asks[0].price) if orderbook.asks else 0.5
            best_limit = min(market_p + 0.01, self.limit)
            shares = round(self.budget / market_p, 2)
            print(f'[{get_wib_now()}] ▶️ Sending Order | Price: {market_p} | Limit: {best_limit}')
            for attempt in range(3):
                try:
                    resp = self.clob.place_order(token_id, best_limit, shares, 'BUY')
                    if resp:
                        return (True, best_limit, shares)
                except Exception as e:
                    if 'Request exception' in str(e) or 'status_code=None' in str(e):
                        time.sleep(3)
                        recent = self.clob.client.get_trades()
                        for t in recent:
                            if t.get('asset_id') == token_id and abs(time.time() - int(t.get('match_time', 0))) < 60:
                                return (True, float(t.get('price', market_p)), float(t.get('size', shares)))
                    elif 'insufficient' in str(e).lower():
                        return (False, 0, 0)
                time.sleep(1)
        except Exception as e:
            print(f"[{get_wib_now()}] Trade Execution Error: {e}")
        return (False, 0, 0)

if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()
    
    threshold = float(os.getenv('DEFAULT_MOMENTUM_THRESHOLD', 0.0004))
    budget = float(os.getenv('DEFAULT_TRADE_SIZE', 1.0))
    limit = float(os.getenv('MAX_PRICE_LIMIT', 0.55))
    query = os.getenv('MARKET_QUERY', 'Bitcoin Up or Down')
    
    bot = HighSpeedScalper(momentum_threshold=threshold, budget_usd=budget, price_limit=limit, market_query=query)
    bot.start_monitoring(interval=2)
