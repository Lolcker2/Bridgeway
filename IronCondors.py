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
        self.preferred_delta = 0.25
        self.bridge = Bridge(self.root, _year, _year+1)
        self.positions = []
        self.preferred_dte = 60
        self.dte_threshold = 21

    def WasExercised(self, _case: list, _call: bool):
        # get the intrinsic value of the option
        premium = _case[CAsk if _call else PAsk]
        intrinsic = max(0, _case[Underlying] - _case[Strike] if _call else _case[Strike] - _case[Underlying])
        extrinsic = premium - intrinsic
        intrinsic_factor = (1 / _case[Dte]) / (1 / self.dte_threshold)  # could save for later
        result = intrinsic_factor * intrinsic > 2 * extrinsic

        if result:
            print(f"stk: {_case[Strike]}, underlying: {_case[Underlying]}")
            print(f"extrinsic: {extrinsic}, intrinsic: {intrinsic}, premium: {premium}, dte: {_case[Dte]}")

        return result

    # _data is the return value of DataByDte
    def NewCall(self, _data: tuple):
        data = self.bridge.ContractByDelta(_data[0], self.date, _data[1], self.preferred_delta, True)
        return Contract(self.root, _data[1], data, True)

    # _data is the return value of DataByDte
    def NewPut(self, _data: tuple):
        data = self.bridge.ContractByDelta(_data[0], self.date, _data[1], self.preferred_delta, False)
        return Contract(self.root, _data[1], data, False)

    # returns a tuple listing all the data along the lifespan of both the call and the put
    def CreatePosition(self):
        data = self.bridge.DataByDte(self.date, self.preferred_dte, True)
        print(f"    >> exp: {data[1]}")
        new_sep = SEP(self.NewCall(data), self.NewPut(data), self.dte_threshold)
        self.money += (new_sep.pair[0].Open() + new_sep.pair[1].Open())
        self.positions.append(new_sep)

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
        _case = _position.pair[0].GetData()
        if _position.pair[0].GetData()[Dte] < self.dte_threshold:     # close both trades
            print(f"  >> position expired {_position.pair[0].GetData()[Dte]}")
            self.money -= (_position.pair[0].Close() + _position.pair[1].Close())
            result = True

        # call was exercised

        # elif self.WasExercised(_case, True):     # close put, buy the earliest call
        #     self.money -= (_position.pair[0].Close() + _position.pair[1].Close())
        #     print(f"-------------------- stk: {_case[Strike]}, underlying: {_case[Underlying]} --------------------\n{_case}")
        #     print(f"  >> call exercised ,stk: {_position.pair[0].strike}")
        #     result = True
        #
        # # put was exercised
        # elif self.WasExercised(_position.pair[1].GetData(), False):     # close call, buy the earliest put
        #     self.money -= (_position.pair[0].Close() + _position.pair[1].Close())
        #     print(f"  >> put exercised ,stk: {_position.pair[1].strike}")
        #     result = True

        # elif

        if result:
            print(f"    >> expiration: {_position.expiration}")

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
    # iron condor: [short sep, long sep] (since both sep have pair of same delta options)
