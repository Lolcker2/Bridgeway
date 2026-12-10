import os
import wget
import time
from Utils.Dates import DateToString, StringToDate
from datetime import timedelta

TICKER_CACHE_LINE_SIZE = 7


def stream_from_cache(_ticker: str, _date: str, _length: int, _index = 4) -> list:

    """
    the master method that fetches historical prices of a stock, and caches it
    args:
        _ticker -> the name of the stock
        _date -> the date of the measurement [accepts only default format]
        _length -> how far back would the measurement go (in days).
    """

    update_cache(_ticker, _date)
    return caching_method(_ticker, _date, _length, _index)


# this method tries to get the data, if failed, rolls back by a day, and tries again
def caching_method(_ticker: str, _date: str, _length: int, _index: int, tries: int = 5) -> list:
    if tries < 0:   # give up
        return [False, False]
    try:
        return _caching_method(_ticker, _date, _length, _index) # get the historical prices form the cache
    except ValueError:  # roll back a single day
        return caching_method(_ticker, DateToString(StringToDate(_date) - timedelta(days=1)), _length, _index, tries-1)


# this method gets the historical data from the cache
def _caching_method(_ticker: str, _date: str, _length: int, _index: int) -> list:
    with open(f"./DataBase/Underlyings/{_ticker}.csv", "r") as file_h:  # open the cache

        ticker_data = file_h.read().replace('\n', ',').split(',')   # turn the cache into a large list
        close_index = ticker_data.index(_date) + _index
        periods = []
        for _ in range(int(_length)):
            periods.append(float(ticker_data[close_index]))
            close_index -= TICKER_CACHE_LINE_SIZE   # go back a single day (whole line)

        return periods


# this method caches a given stock
def cache_ticker(_name: str):
    path = 'DataBase/Underlyings/' + _name + '.csv'
    print(f"path: {path}")
    if os.path.exists(path): # if the cache exists, delete it
        os.remove(path)

    url = f"https://query1.finance.yahoo.com/v7/finance/download/{_name}?period1=728265600&period2={int(time.time())}&interval=1d&events=history&includeAdjustedClose=true"
    print(f"url: {url}")
    wget.download(url, path)    # get the new cache


# this method checks if a new cache must be acquired
def update_cache(_ticker: str, _date: str):
    try:
        should_update = False

        with open(f"DataBase/Underlyings/{_ticker}.csv", "r") as file_h:
            latest_date = file_h.read().split('\n')[-1].split(',')[0]   # get the latest date stored in the cache

            if StringToDate(latest_date) < StringToDate(_date): # if the latest date in cache is out of date,
                should_update = True    # set the should_update flag to true

        if should_update:   # if the cache has to be updated, update it
            cache_ticker(_ticker)

    except FileNotFoundError:   # assuming that there is no cache, then install it
        cache_ticker(_ticker)

if __name__ == '__main__':
    # cache_ticker('AAPL')
    r = stream_from_cache('AAPL', '2024-05-13', 5)
    print(r)
    # change dates from str to date -> DateToString
    # add path as a variable
