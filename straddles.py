from Utils.Dates import StringToDate, DateToPoint, DateToString
from datetime import date, timedelta
from Utils.DataBridge import Bridge
from Utils.Contract import Contract
from Utils.Constants import *
from Header import SEP
import sys


class Collector:
    def __init__(self, _start: date, _end: date, _year):
        self.root = "aapl"
        self.date = _start
        self.end_date = _end
        self.money = 100_000
        self.preferred_delta = 0.1
        self.bridge = Bridge(self.root, _year, _year+1)
        self.positions = []
        self.long_preferred_dte = 120
        self.short_preferred_dte = 21
        self.dte_threshold = 21

        self.check_delta = 0.15

        # credit to debit ratio
        self.preferred_ctd = 2
        self.minimum_ctd = 1.5

    def WasExercised(self, _case: list, _call: bool):
        # get the intrinsic value of the option
        premium = _case[CAsk if _call else PAsk]
        intrinsic = max(0, _case[Underlying] - _case[Strike] if _call else _case[Strike] - _case[Underlying])
        extrinsic = premium - intrinsic
        # intrinsic_factor = (1 / _case[Dte]) / (1 / self.dte_threshold)  # could save for later
        result = 1 * intrinsic > 2 * extrinsic

        if result:
            print(f"stk: {_case[Strike]}, underlying: {_case[Underlying]}")
            print(f"extrinsic: {extrinsic}, intrinsic: {intrinsic}, premium: {premium}, dte: {_case[Dte]}")

        return result

    # _data is the return value of DataByDte
    def NewCall(self, _data: list, _exp: date):
        return Contract(self.root, _exp, _data, True)

    # _data is the return value of DataByDte
    def NewPut(self, _data: list, _exp: date):
        return Contract(self.root, _exp, _data, False)

    # returns a tuple listing all the data along the lifespan of both the call and the put
    def CreatePosition(self):
        df, exp = self.bridge.DataByDte(self.date, self.short_preferred_dte, True)
        underlying = df.set_index('[UNDERLYING_LAST]').iloc[0].name
        strike = self.bridge.GetATMStrike(self.date, exp)
        print(f"strike: {strike}, underlying: {underlying}, exp: {exp}")
        data = self.bridge.OptionLookup(strike, self.date, exp)
        new_sep = SEP(self.NewCall(data, exp), self.NewPut(data, exp), self.dte_threshold)
        cost = (new_sep.pair[0].Open() + new_sep.pair[1].Open())
        self.match_cost(cost)

        self.money -= cost
        self.positions.append(new_sep)

    # currently only calls, use calls for delta, check 2 by delta
    def match_cost(self, _cost: float):
        print(f"cost: {_cost}, money: {self.money}")
        df, exp = self.bridge.DataByDte(self.date, self.long_preferred_dte, True)
        new_df = df.set_index('[C_DELTA]').sort_index()
        for delta in list(new_df.index):

            put = self.bridge.ContractByDelta(df, self.date, exp, -1*delta, False)

            if delta > self.check_delta:
                print(f"CALL delta:{delta}, price:{new_df.loc[delta].loc['[C_ASK]']}")
                print(f"PUT delta: {put[0][PDelta]}, price: {put[0][PAsk]}")
                break



        quit()
        # get df sorted by delta


    def Backtest(self):
        while 1:
            if self.date == self.end_date:  # 1 year has passed
                break

            if self.date.day == 6:  # every month, enter a position
                print(f"> {DateToString(self.date)} -- New Position -- \n  >> money: {self.money}")
                self.CreatePosition()

            removed = []    # list of all positions that will be closed
            # print(f"{self.positions}")
            for position in self.positions:
                if self.ManagePosition(position):   # need to close this position
                    print(f"    >> removing position {DateToString(position.expiration)}, date: {self.date}")
                    removed.append(position)
                    continue

                position.Step()

            for position in removed:    # for each position that should be closed
                self.positions.remove(position)     # close it

            self.date += timedelta(days=1)  # increment the date
        print(f"> money: {self.money}")

    def ManagePosition(self, _position: SEP):
        result = False  # should close
        case = _position.pair[0].GetData()
        if _position.HasExpired(self.date) or case[Dte] < self.dte_threshold:  # close both trades
            print(f"  >> position expired")
            result = True
        elif self.WasExercised(_position.pair[0].GetData(), True):
            profit = 100 * (case[Underlying] - case[Strike])
            print(f"  >> call exercised for {profit}")
            result = True
            self.money += profit

        elif self.WasExercised(_position.pair[1].GetData(), False):
            profit = 100 * (case[Strike] - case[Underlying])
            print(f"  >> put exercised for {profit}")
            result = True
            self.money += profit
        return result


if __name__ == '__main__':
    # file_handler = open('DeltaRolling20.txt', 'w')
    # stdout = sys.stdout
    # sys.stdout = file_handler

    year = 2021
    start = date(year, 1, 6)
    end = date(year+1, 1, 6)
    app = Collector(start, end, year)
    app.Backtest()

    # file_handler..Close()
