import pandas as pd
import numpy as np
import os

def run_backtest(trades_csv, market_csv):
    if not os.path.exists(trades_csv) or not os.path.exists(market_csv):
        print(f'Missing files: {trades_csv} or {market_csv}')
        return
    trades = pd.read_csv(trades_csv)
    market = pd.read_csv(market_csv)
    trades['dt'] = pd.to_datetime(trades['timestamp'], unit='s')
    market['dt'] = pd.to_datetime(market['timestamp'], unit='s')
    trades = trades.sort_values('dt')
    market = market.sort_values('dt')
    market['btc_change_5m'] = market['close'].pct_change(5)
    merged = pd.merge_asof(trades, market[['dt', 'close', 'btc_change_5m']], on='dt', direction='backward')
    btc_trades = merged[merged['title'].str.contains('Bitcoin|BTC', case=False)].copy()
    if btc_trades.empty:
        print('Tidak ada trade Bitcoin untuk di-backtest.')
        return
    btc_trades['momentum_signal'] = np.where(btc_trades['btc_change_5m'] > 0.0004, 'UP', np.where(btc_trades['btc_change_5m'] < -0.0004, 'DOWN', 'NEUTRAL'))
    print(f'--- Hasil Backtest (Momentum Analysis) ---')
    print(f'Total Bitcoin Trades Analyzed: {len(btc_trades)}')

    def is_win(row):
        outcome = str(row['outcome']).lower()
        signal = row['momentum_signal']
        if signal == 'UP' and any((x in outcome for x in ['up', 'yes', 'above'])):
            return True
        if signal == 'DOWN' and any((x in outcome for x in ['down', 'no', 'below'])):
            return True
        return False
    btc_trades['is_correct_momentum'] = btc_trades.apply(is_win, axis=1)
    accuracy = btc_trades['is_correct_momentum'].mean() * 100
    print(f'Momentum Alignment Accuracy: {accuracy:.2f}%')
    return btc_trades
if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    trades_path = os.path.join(base_dir, 'data', 'trades_history.csv')
    market_path = os.path.join(base_dir, 'data', 'btc_market_data.csv')
    run_backtest(trades_path, market_path)