import json
from src.clob_client import PolymarketCLOB

def scan_crypto_markets(clob_client=None):
    print('Memindai pasar kripto aktif di Polymarket...')
    try:
        clob = clob_client if clob_client else PolymarketCLOB()
        response = clob.get_active_markets()
        markets = response.get('data', response) if isinstance(response, dict) else response
        if not isinstance(markets, list) or (len(markets) > 0 and (not isinstance(markets[0], dict))):
            print(f'Format respons tidak dikenali: {type(markets)}')
            return []
        crypto_markets = []
        for market in markets:
            if not isinstance(market, dict):
                continue
            title = market.get('question', '')
            if not title:
                continue
            title_lower = title.lower()
            if ('btc' in title_lower or 'bitcoin' in title_lower) and 'up or down' in title_lower:
                crypto_markets.append({'title': market.get('question'), 'active': market.get('active'), 'accepting_orders': market.get('accepting_orders'), 'tokens': market.get('tokens'), 'end_time': market.get('end_time')})
        return crypto_markets
    except Exception as e:
        print(f'Error scanning markets: {e}')
        return []
if __name__ == '__main__':
    markets = scan_crypto_markets()
    print(f'\nDitemukan {len(markets)} pasar kripto yang relevan:\n')
    for m in markets:
        print(f"- {m['title']}")
        for t in m['tokens']:
            print(f"  > Token ID ({t['outcome']}): {t['token_id']}")
        print('-' * 30)