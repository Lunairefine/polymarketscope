import requests
import pandas as pd
import os
import time
from datetime import datetime

def fetch_coinbase_btc_data(start_ts, end_ts):
    url = 'https://api.exchange.coinbase.com/products/BTC-USD/candles'
    all_data = []
    current_start = start_ts
    print(f'Mengambil data harga BTC dari Coinbase...')
    while current_start < end_ts:
        batch_end = min(current_start + 300 * 60, end_ts)
        params = {'granularity': 60, 'start': datetime.utcfromtimestamp(current_start).isoformat(), 'end': datetime.utcfromtimestamp(batch_end).isoformat()}
        try:
            r = requests.get(url, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            if not data:
                break
            all_data.extend(data)
            current_start = batch_end
            print(f'Berhasil menarik {len(all_data)} candle menit dari Coinbase...')
            time.sleep(0.5)
        except Exception as e:
            print(f'Error fetching Coinbase data: {e}')
            break
    return all_data
if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    trades_path = os.path.join(base_dir, 'data', 'trades_history.csv')
    if not os.path.exists(trades_path):
        print(f'Trades history not found at {trades_path}. Fallback to current time.')
        end_ts = int(time.time())
        start_ts = end_ts - 86400
    else:
        df = pd.read_csv(trades_path)
        start_ts = int(df['timestamp'].min()) - 3600
        end_ts = int(df['timestamp'].max()) + 3600
    btc_data = fetch_coinbase_btc_data(start_ts, end_ts)
    if btc_data:
        columns = ['timestamp', 'low', 'high', 'open', 'close', 'volume']
        btc_df = pd.DataFrame(btc_data, columns=columns)
        btc_df = btc_df.sort_values('timestamp')
        output_path = os.path.join(base_dir, 'data', 'btc_market_data.csv')
        btc_df.to_csv(output_path, index=False)
        print(f"Data BTC Coinbase disimpan di '{output_path}'")