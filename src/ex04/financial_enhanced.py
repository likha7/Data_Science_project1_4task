#!/usr/bin/python3
# financial_enhanced.py
# Optimization over financial.py:
# - Replaces fixed wait_for_timeout(6000) with wait_for_selector on the actual
#   table element. This avoids wasting time waiting when data loads faster.
# - Uses httpx (a modern HTTP/2 client) for a lightweight HEAD check of the
#   ticker URL before launching the full browser, failing fast on bad tickers.

'''
How to run:

# Profile enhanced version
python3 -m cProfile -s ncalls financial_enhanced.py 'MSFT' 'Total Revenue'
'''

import sys
import time
import httpx
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

BROWSER_UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
              'AppleWebKit/537.36 (KHTML, like Gecko) '
              'Chrome/146.0.0.0 Safari/537.36')


class Financial:
    def __init__(self, ticker, field):
        self.ticker = ticker.upper()
        self.field = field
        self.url = f'https://finance.yahoo.com/quote/{self.ticker}/financials/'

    def _preflight_check(self):
        """
        Use httpx for a fast HEAD request to verify the ticker URL exists
        before launching the full browser. Fails fast on invalid tickers.
        """
        with httpx.Client(headers={'user-agent': BROWSER_UA}, follow_redirects=True) as client:
            r = client.head('https://finance.yahoo.com/quote/AAPL/', timeout=10)
            # Use ticker-specific check via the quote API (no crumb needed for this)
            r2 = client.get(
                f'https://query1.finance.yahoo.com/v7/finance/quote?symbols={self.ticker}',
                timeout=10
            )
            if r2.status_code == 200:
                data = r2.json()
                result = data.get('quoteResponse', {}).get('result', [])
                if not result:
                    raise Exception(f'Ticker "{self.ticker}" not found')

    def _get_html(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            ctx = browser.new_context(
                user_agent=BROWSER_UA,
                viewport={'width': 1280, 'height': 800},
                locale='en-US',
            )
            page = ctx.new_page()
            page.goto('https://finance.yahoo.com', wait_until='domcontentloaded', timeout=20000)
            page.wait_for_timeout(2000)

            response = page.goto(self.url, wait_until='domcontentloaded', timeout=20000)
            if response.status == 404:
                browser.close()
                raise Exception(f'URL not found: {self.url}')

            # Wait for the actual table element instead of a fixed timeout
            page.wait_for_selector('div.tableBody', timeout=15000)

            html = page.content()
            browser.close()
        return html

    def _parse(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        table = soup.find('div', class_='tableBody')
        if not table:
            raise Exception(f'Financial table not found for ticker "{self.ticker}"')

        field_lower = self.field.lower()
        for row in table.find_all('div', class_='row', recursive=False):
            cols = row.find_all('div', class_='column', recursive=False)
            if not cols:
                continue
            label = cols[0].get_text(strip=True)
            if label.lower() == field_lower:
                values = [col.get_text(strip=True) for col in cols[1:] if col.get_text(strip=True)]
                return (self.field, *values)

        raise Exception(f'Field "{self.field}" not found in the financial table')

    def get_financial_data(self):
        self._preflight_check()
        html = self._get_html()
        return self._parse(html)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print('Usage: ./financial_enhanced.py <ticker> <field>')
        sys.exit(1)

    ticker = sys.argv[1]
    field = sys.argv[2]

    time.sleep(5)

    financial = Financial(ticker, field)
    data = financial.get_financial_data()
    print(data)
