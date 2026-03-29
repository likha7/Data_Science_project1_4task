#!/usr/bin/python3


'''
How to run:

# Profile financial.py
python3 -m cProfile -s tottime financial.py 'AAPL' 'Total Revenue'
'''


import sys
import time
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


class Financial:
    def __init__(self, ticker, field):
        self.ticker = ticker.upper()
        self.field = field
        self.url = f'https://finance.yahoo.com/quote/{self.ticker}/financials/'

    def _get_html(self):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            ctx = browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                           'AppleWebKit/537.36 (KHTML, like Gecko) '
                           'Chrome/146.0.0.0 Safari/537.36',
                viewport={'width': 1280, 'height': 800},
                locale='en-US',
            )
            page = ctx.new_page()
            # Visit homepage first to establish session/cookies
            page.goto('https://finance.yahoo.com', wait_until='domcontentloaded', timeout=20000)
            page.wait_for_timeout(2000)
            # Navigate to financials page
            response = page.goto(self.url, wait_until='domcontentloaded', timeout=20000)
            if response.status == 404:
                browser.close()
                raise Exception(f'URL not found: {self.url}')
            # Wait for the financial table to render
            page.wait_for_timeout(6000)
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
        html = self._get_html()
        return self._parse(html)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print('Usage: ./financial.py <ticker> <field>')
        sys.exit(1)

    ticker = sys.argv[1]
    field = sys.argv[2]

    financial = Financial(ticker, field)
    data = financial.get_financial_data()
    print(data)

# with Solikha <3