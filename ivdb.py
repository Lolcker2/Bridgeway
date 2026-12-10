from pandas import read_csv, DataFrame, concat
from os.path import isfile
from Utils.DataBridge import Bridge
from datetime import date, timedelta
from Utils.Dates import StringToDate, DateToString

year = 2023
root = "aapl"
filename = f'{root.upper()}-{year}_vol.csv'

if not isfile(filename):
    print(f"hey")
    open(filename, "w")


# 1. strike distance between some range
# 2. sort by volume
# since deep options wont have a significand volume, I wont yet filter those out
def sort(_df: DataFrame, _call: bool = True) -> DataFrame:
    # volume is daily, need to compose a montly or smt
    new_df = _df.set_index('[C_VOLUME]' if _call else '[P_VOLUME]').sort_index()
    return new_df.set_index('[C_IV]' if _call else '[P_IV]')


def do(_db: DataFrame, _exp: str, _date: date):
    print(f"exp: {_exp}, date: {_date}")
    # db could be manipulated beforehand for the right strikes
    db = _db.set_index('[EXPIRE_DATE]').loc[_exp]
    db = db.set_index('[QUOTE_DATE]')
    closest_date = b.GetClosestMarketDay(_date, list(set(db.index)))
    db = db.loc[closest_date]

    # c_iv = list(set(sort(db).index))
    db = db.set_index('[STRIKE]').sort_index()
    temp = list(db.index)
    c_iv = list(db.set_index('[C_IV]').index)
    c_iv = [float(format(item, ".2f")) for item in c_iv]
    p_iv = list(set(sort(db, False).index))

    result = aggregate(c_iv, temp)
    dictionary = dict()
    dictionary.update({date: result})

    return
    # result = read_csv(filename)  # + perv years
    # iv = 2
    # total_list = list(result.set_index('IV').index)
    # high = max(total_list)
    # low = min(total_list)
    # ivr = (iv - low) / (high - low)  # need to fetch current iv,

# might
# be
# able
# to
# do
# them
# both in 1
# run.
# save
# flaw: first year no ivr


def aggregate(_callIV: list, _putIV):
    print(f"calls: {_callIV}")
    print(f"calls: {_putIV}")
    return 10
# volume weighed iv,
# could
# use
# volume / volume_high as the
# weight

if __name__ == '__main__':
    b = Bridge('aapl', 2021, 2022)
    exps = b.get_expirations()
    do(b.df, exps[3], date(2021, 1, 20))
    do(b.df, exps[3], date(2021, 1, 9))











20.5
11.5
6.4
2.4
25.3
24.3
18.3
11.3
10.3
28.2
7.2
29.1

11*340

3740



















































