import os
import sys
import subprocess
import json

def run_command(command):
    print(f"Executing: {' '.join(command)}")
    try:
        # Menambahkan variabel lingkungan agar tidak menulis cache pyc
        env = os.environ.copy()
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        subprocess.check_call(command, env=env)
    except subprocess.CalledProcessError as e:
        print(f'Error executing command: {e}')
        sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print('Usage: python run.py [setup|fetch|analyze|backtest|bot|trade|report]')
        sys.exit(1)

    action = sys.argv[1].lower()
    
    # Memastikan kita berada di direktori yang benar untuk menemukan file src/
    # Jika dijalankan dari luar folder polymarket_engine
    if not os.path.exists('src') and os.path.exists('polymarket_engine/src'):
        os.chdir('polymarket_engine')

    if action == 'setup':
        run_command([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    elif action == 'fetch':
        run_command([sys.executable, 'src/fetch_trades.py'])
        run_command([sys.executable, 'src/fetch_market_data.py'])
    elif action == 'analyze':
        run_command([sys.executable, 'src/analyze_strategy.py'])
    elif action == 'backtest':
        run_command([sys.executable, 'src/backtest.py'])
    elif action == 'bot':
        run_command([sys.executable, 'src/trading_bot.py'])
    elif action == 'report':
        report_path = '../report.md' if os.path.exists('../report.md') else 'REPORT.md'
        if os.path.exists(report_path):
            with open(report_path, 'r') as f:
                print(f.read())
        else:
            print("Report file not found.")
    elif action == 'trade':
        from src.clob_client import PolymarketCLOB
        if len(sys.argv) < 5:
            print('Usage: python run.py trade --token <id> --price <val> --size <val> --side <BUY|SELL>')
            sys.exit(1)
        try:
            token = sys.argv[sys.argv.index('--token') + 1]
            price = float(sys.argv[sys.argv.index('--price') + 1])
            size = float(sys.argv[sys.argv.index('--size') + 1])
            side = sys.argv[sys.argv.index('--side') + 1]
            clob = PolymarketCLOB()
            resp = clob.place_order(token, price, size, side)
            print(json.dumps(resp, indent=2))
        except Exception as e:
            print(f"Trade Error: {e}")
    else:
        print(f'Unknown action: {action}')

if __name__ == '__main__':
    main()
