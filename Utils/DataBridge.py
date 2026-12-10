from pandas import read_csv, DataFrame, concat
from Utils.Constants import *
from Utils.Dates import *


class Bridge:
    def __init__(self, _ticker: str, _min_year: int, _max_year: int):
        self.ticker = _ticker.upper()
        self.db_dir = r'C:\Users\Eyal\Coding\old\Locker Token\programs\V9/DataBase'
        self.df: DataFrame = DataFrame()

        years = [i for i in range(_min_year, _max_year+1)]
        self.filenames = [self.db_dir + '/' + self.ticker + '-' + str(year) + '.csv' for year in years]

        self.init()

    def init(self):
        dfs = []
        for filename in self.filenames:
            dfs.append(read_csv(filename))
        self.df = concat(dfs)

    def OptionLookup(self, _strike: float, _date: date, _expiration: date) -> list:
        new_df = self.df.set_index('[EXPIRE_DATE]')
        new_df = new_df.loc[DateToString(_expiration)].set_index('[STRIKE]')   # settling on the given expiration
        new_df = new_df.loc[_strike].set_index('[QUOTE_DATE]').sort_index()     # settling on the given strike

        indices = list(new_df.index)
        closest_date = StringToDate(self.GetClosestMarketDay(_date, indices))
        index = indices.index(new_df.loc[DateToString(closest_date)].name)     # finding the index of the given date

        data_list = []
        # indices = indices[index:]   # filtering out all the dates before the given date

        for i in range(index, len(indices)):
            data_list.append([indices[i], *list(new_df.iloc[i])])   # [date, ...data] basically
            data_list[-1].insert(Strike, _strike)   # insert the strike into the data list

        return data_list

    def get_expirations(self) -> list:  # could potentially use sort index
        new_df = self.df.set_index('[EXPIRE_DATE]')
        lst = list(set(new_df.index))
        lst.sort(key=datestrToInt)
        return lst

    def GetNextExpiration(self, _expiration: date, _expirations: list = None) -> date:
        if _expirations:
            expiration_str = DateToString(_expiration)
            prev = _expirations[0]
            for exp in _expirations:
                if exp > expiration_str:
                    return StringToDate(prev)
                prev = exp

        return self.GetNextExpiration(_expiration, self.get_expirations())

    # ------------------------------------
    def CloseITMOption(self, _date: date, _strike: int, _call: bool = True, _expirations: list = None):
        if _expirations:
            _exp = DateToString(self.GetNextExpiration(_date, _expirations))
            new_df = self.df.set_index('[EXPIRE_DATE]').loc[_exp]
            new_df = new_df.set_index('[STRIKE]').loc[_strike]
            new_df = new_df.set_index('[QUOTE_DATE]').sort_index()
            closest_day = self.GetClosestMarketDay(_date, list(new_df.index))
            x = new_df.loc[closest_day]
            print(f"x: {x}")
            x = [closest_day, *list(x)]
            x.insert(Strike, _strike)
            print(f"x: {x[Strike]}")
            return x

        return self.CloseITMOption(_date, _strike, _call, self.get_expirations())

    # ------------------->
    #  under delta over
    def ContractByDelta(self, _df: DataFrame, _date: date, _expiration: date, _delta: float, _call: bool = True, _over: bool = True) -> list:
        new_df = _df.set_index('[C_DELTA]' if _call else '[P_DELTA]').sort_index()   # sorting by the delta

        index = 0
        indices = list(new_df.index)

        for index in range(len(indices)):
            # print(f"dlt: {indices[index]}, delta: {_delta}")
            if indices[index] > _delta:
                break

        strike = new_df.iloc[index].loc['[STRIKE]'] if _over else new_df.iloc[index - 1].loc['[STRIKE]']
        return self.OptionLookup(strike, _date, _expiration)

    # ------------------->
    # today under dte over
    # returns (DataFrame, expiration)
    def DataByDte(self, _date: date, _dte: int, _under: bool = True) -> (DataFrame, date):
        try:
            new_df: DataFrame
            new_df = self.df.set_index('[QUOTE_DATE]')
            closest_date = StringToDate(self.GetClosestMarketDay(_date, list(set(new_df.index))))
            new_df = new_df.loc[DateToString(closest_date)]
            new_df = new_df.set_index('[DTE]')
            dte_list = list(set(new_df.index))
            dte_list.sort()
            # print(f" [@] dte list: {dte_list}")
            inv_dte_list = [abs(_dte - i) for i in dte_list] if _under else [i - _dte for i in dte_list]
            dte = dte_list[inv_dte_list.index(min(inv_dte_list))] if _under else dte_list[
                inv_dte_list.index(min([i for i in inv_dte_list if i > 0]))]
            # print(f" [@] dte: {dte}")
            new_df = new_df.loc[dte].set_index('[EXPIRE_DATE]')
            return new_df, StringToDate(new_df.index[0])
        except KeyError as e:
            pass

    @staticmethod
    # _market_days -> list of all days when the market is open
    def GetClosestMarketDay(_date: date, _market_days: list, _backwards: bool = True):
        # will use a linear scan
        _lst = [abs(StringToDate(day) - _date) for day in _market_days] # no abs shit
        return _market_days[_lst.index(min(_lst))]

    def GetATMStrike(self, _date: date, _exp: date) -> float:
        new_df = self.df.set_index('[EXPIRE_DATE]').loc[DateToString(_exp)]
        new_df = new_df.set_index('[QUOTE_DATE]')
        closest_day = self.GetClosestMarketDay(_date, list(new_df.index))
        new_df = new_df.loc[closest_day]
        new_df = new_df.set_index('[STRIKE]').sort_index()

        i = 0
        for i in range(len(new_df.index)):
            if float(new_df.iloc[i].loc['[C_DELTA]']) < 0.5:
                break

        return float(new_df.iloc[i].name)



if __name__ == '__main__':
    b = Bridge('aapl', 2022, 2023)
    # b.df.set_index('[UNDERLYING_LAST]').sort_index()
    # print(list(set(b.df.index)))
    #print(f"exps: {b.get_expirations()}")
    # testing_date = date(2022, 2, 1)
    # testing_exp = date(2022, 2, 18)
    # stk = b.GetATMStrike(testing_date, testing_exp)
    # print(b.OptionLookup(stk, testing_date, testing_exp))
    # print(b.CloseITMOption(testing_date, 180, True, b.get_expirations()))
    # data, expiration = b.DataByDte(testing_date, 120)
    # b.ContractByDelta(data, testing_date, expiration, 0.2)

    print(b.get_expirations())
