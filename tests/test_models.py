import unittest
import numpy as np
import numpy as np
from microstructure import *

def test_fifo():
    b = OrderBook()
    b.submit('a', 'sell', 4, 101)
    b.submit('b', 'sell', 5, 101)
    r = b.submit('c', 'buy', 6, 101)
    assert [t['maker'] for t in r['fills']] == ['a', 'b']
    assert b.depth('sell') == [(101, 3)]

def test_best_price():
    b = OrderBook()
    b.submit('a', 'sell', 2, 102)
    b.submit('b', 'sell', 2, 101)
    assert b.submit('c', 'buy', 3)['fills'][0]['price'] == 101

def test_cancel_and_market_remainder():
    b = OrderBook()
    b.submit('a', 'sell', 2, 101)
    assert b.cancel('a')
    r = b.submit('b', 'buy', 5)
    assert r['remaining'] == 5 and (not r['resting'])

def test_spread():
    b = OrderBook()
    b.submit('a', 'sell', 6, 102)
    b.submit('b', 'buy', 2, 100)
    assert b.snapshot()['spread'] == 2 and b.snapshot()['imbalance'] == -0.5

def test_no_cross():
    b = OrderBook()
    b.submit('a', 'sell', 1, 101)
    b.submit('b', 'buy', 2, 100)
    assert not b.trades

def test_schedule():
    assert schedule(11, [1, 2, 1]).sum() == 11
    assert np.allclose(optimal_liquidation(100, 5, 1, 0), 20, atol=0.0001)
    assert optimal_liquidation(100, 5, 1, 3)[0] > 20

def test_vwap():
    assert vwap([{'price': 100, 'quantity': 3}, {'price': 104, 'quantity': 1}]) == 101

def test_duplicate():
    b = OrderBook()
    b.submit('a', 'buy', 2, 100)
    b.cancel('a')
    with unittest.TestCase().assertRaises(ValueError):
        b.submit('a', 'buy', 2, 100)

def load_tests(loader, tests, pattern):
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f))
