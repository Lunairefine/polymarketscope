import pandas as pd
import os

def analyze_trades(csv_path):
    if not os.path.exists(csv_path):
        print(f'File {csv_path} tidak ditemukan.')
        return
    df = pd.read_csv(csv_path)
    print(f'Menganalisis {len(df)} transaksi...\n')
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s', errors='coerce')
    summary = {'Total Trades': len(df), 'Unique Markets': df['title'].nunique(), 'Sides': df['side'].value_counts().to_dict(), 'Top Markets': df['title'].value_counts().head(5).to_dict()}
    print('--- Ringkasan Trading ---')
    for k, v in summary.items():
        print(f'{k}: {v}')
    df['hour'] = df['timestamp'].dt.hour
    top_hours = df['hour'].value_counts().head(3).index.tolist()
    print(f'\nJam Aktif Teratas (UTC): {top_hours}')
if __name__ == '__main__':
    analyze_trades('data/trades_history.csv')