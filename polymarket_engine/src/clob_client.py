import os
import json
from dotenv import load_dotenv
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import OrderArgs
load_dotenv()

class PolymarketCLOB:

    def __init__(self):
        self.host = os.getenv('HOST', 'https://clob.polymarket.com')
        self.key = os.getenv('PrivateKeys')
        self.funder = os.getenv('FUNDER')
        self.chain_id = int(os.getenv('CHAIN_ID', '137'))
        if not self.key or not self.funder:
            raise ValueError('PrivateKeys and FUNDER must be set in .env file')
        self.client = ClobClient(host=self.host, key=self.key, chain_id=self.chain_id, signature_type=2, funder=self.funder)
        creds = self.client.create_or_derive_api_creds()
        self.client.set_api_creds(creds)
        print(f'Authenticated as: {self.client.get_address()}')

    def get_active_markets(self, next_cursor=''):
        return self.client.get_markets(next_cursor=next_cursor)

    def get_market_book(self, token_id):
        return self.client.get_order_book(token_id)

    def place_order(self, token_id, price, size, side='BUY'):
        order_args = OrderArgs(price=price, size=size, side=side, token_id=token_id)
        return self.client.create_and_post_order(order_args)
if __name__ == '__main__':
    try:
        clob = PolymarketCLOB()
        print('Success: CLOB Client initialized.')
    except Exception as e:
        print(f'Error: {e}')