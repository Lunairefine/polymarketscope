import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv

def fetch_all_trades(wallet_address):
    base_url = 'https://data-api.polymarket.com/trades'
    all_trades = []
    limit = 1000
    offset = 0
    print(f'Memulai penarikan data transaksi untuk: {wallet_address}')
    while True:
        params = {'user': wallet_address, 'limit': limit, 'offset': offset}
        try:
            response = requests.get(base_url, params=params, timeout=30.0)
            response.raise_for_status()
            trades = response.json()
            if not trades:
                break
            all_trades.extend(trades)
            print(f'Berhasil menarik {len(all_trades)} transaksi...')
            if len(trades) < limit:
                break
            offset += limit
            time.sleep(1)
        except Exception as e:
            print(f'Terjadi kesalahan saat offset {offset}: {e}')
            break
    return all_trades

if __name__ == '__main__':
    load_dotenv()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    wallet = os.getenv('FUNDER')
    if not wallet:
        print('Error: FUNDER (Wallet Address) must be set in .env file')
    else:
        trades_data = fetch_all_trades(wallet)
        if trades_data:
            df = pd.DataFrame(trades_data)
            csv_path = os.path.join(data_dir, 'trades_history.csv')
            df.to_csv(csv_path, index=False)
            print(f"Total {len(df)} transaksi disimpan di '{csv_path}'")
        else:
            print('Tidak ada data yang ditemukan.')
