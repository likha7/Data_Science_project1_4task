#!/usr/bin/python3
'''
python3 -m pytest financial_test.py -v
'''

import re
import pytest
from financial import Financial

# ---------------------------------------------------------------------------
# Minimal HTML fixture for testing _parse() without any network calls
# ---------------------------------------------------------------------------

MOCK_HTML = """
<html><body>
<div class="tableBody">
  <div class="row">
    <div class="column sticky">Total Revenue</div>
    <div class="column">391,035,000</div>
    <div class="column">383,285,000</div>
    <div class="column">394,328,000</div>
  </div>
  <div class="row">
    <div class="column sticky">Gross Profit</div>
    <div class="column">180,683,000</div>
    <div class="column">169,148,000</div>
    <div class="column">170,782,000</div>
  </div>
</div>
</body></html>
"""

MOCK_HTML_NO_TABLE = "<html><body><p>Nothing here</p></body></html>"


# ---------------------------------------------------------------------------
# Session-scoped fixture — launches the browser ONCE for all network tests
# ---------------------------------------------------------------------------

@pytest.fixture(scope='session')
def aapl_total_revenue():
    """Real network call to Yahoo Finance. Runs once per test session."""
    return Financial('AAPL', 'Total Revenue').get_financial_data()


# ---------------------------------------------------------------------------
# Tests for _parse()  (no network — fast)
# ---------------------------------------------------------------------------

class TestParse:

    def test_returns_tuple(self):
        f = Financial('AAPL', 'Total Revenue')
        result = f._parse(MOCK_HTML)
        assert isinstance(result, tuple)

    def test_first_element_is_field_name(self):
        f = Financial('AAPL', 'Total Revenue')
        result = f._parse(MOCK_HTML)
        assert result[0] == 'Total Revenue'

    def test_values_after_field_name(self):
        f = Financial('AAPL', 'Total Revenue')
        result = f._parse(MOCK_HTML)
        # Should be (field, val1, val2, val3)
        assert len(result) == 4
        assert result[1] == '391,035,000'
        assert result[2] == '383,285,000'
        assert result[3] == '394,328,000'

    def test_case_insensitive_field_lookup(self):
        """Field matching is case-insensitive; returned label preserves input case."""
        f = Financial('AAPL', 'total revenue')
        result = f._parse(MOCK_HTML)
        assert result[0] == 'total revenue'   # preserves what we asked for
        assert result[1] == '391,035,000'

    def test_raises_exception_for_unknown_field(self):
        f = Financial('AAPL', 'Nonexistent Field')
        with pytest.raises(Exception, match='not found'):
            f._parse(MOCK_HTML)

    def test_raises_exception_when_no_table(self):
        f = Financial('AAPL', 'Total Revenue')
        with pytest.raises(Exception, match='not found'):
            f._parse(MOCK_HTML_NO_TABLE)

    def test_different_field_gross_profit(self):
        f = Financial('AAPL', 'Gross Profit')
        result = f._parse(MOCK_HTML)
        assert isinstance(result, tuple)
        assert result[0] == 'Gross Profit'
        assert result[1] == '180,683,000'


# ---------------------------------------------------------------------------
# Tests for get_financial_data()  (requires network + Playwright)
# ---------------------------------------------------------------------------

class TestGetFinancialData:

    def test_return_type_is_tuple(self, aapl_total_revenue):
        assert isinstance(aapl_total_revenue, tuple)

    def test_first_element_is_field_name(self, aapl_total_revenue):
        assert aapl_total_revenue[0] == 'Total Revenue'

    def test_has_multiple_years_of_data(self, aapl_total_revenue):
        # Yahoo Finance shows 4–5 years; at minimum we expect 3
        assert len(aapl_total_revenue) >= 4

    def test_values_are_formatted_number_strings(self, aapl_total_revenue):
        """Every value after the field name should be a comma-formatted number."""
        pattern = re.compile(r'^\d{1,3}(,\d{3})*$')
        for value in aapl_total_revenue[1:]:
            assert pattern.match(value), f'"{value}" is not a formatted number'

    def test_revenue_is_plausible(self, aapl_total_revenue):
        """AAPL total revenue should be in the hundreds of billions (>200,000,000 thousands)."""
        most_recent = int(aapl_total_revenue[1].replace(',', ''))
        assert most_recent > 200_000_000

    def test_invalid_ticker_raises_exception(self):
        with pytest.raises(Exception):
            Financial('INVALIDTICKER_XYZ123', 'Total Revenue').get_financial_data()

    def test_invalid_field_raises_exception(self):
        with pytest.raises(Exception, match='not found'):
            Financial('AAPL', 'Completely Fake Field').get_financial_data()

    def test_ticker_is_uppercased(self):
        """Lowercase ticker input should work the same as uppercase."""
        result = Financial('aapl', 'Total Revenue').get_financial_data()
        assert isinstance(result, tuple)
        assert result[0] == 'Total Revenue'
