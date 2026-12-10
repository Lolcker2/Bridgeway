import numpy

from Utils.Dates import StringToDate, DateToPoint, DateToString
from datetime import date, timedelta
from Utils.DataBridge import Bridge
from Utils.Contract import Contract
from Utils.Constants import *
from Header import SEP


class PC_Spreader:
    def __init__(self, _start: date, _end: date, _year):
        self.root = "aapl"
        self.date = _start
        self.end_date = _end
        self.money = 100_000

        self.exit_threshold = 0.04
        self.entry_threshold = 1.5 * self.exit_threshold
        print(f"entry @{self.entry_threshold}")

        self.bridge = Bridge(self.root, _year, _year+1)
        self.positions = []
        self.preferred_dte = 45
        self.dte_threshold = 21

    def CreatePosition(self):
        data, expiration = self.bridge.DataByDte(self.date, self.preferred_dte, True)
        strikes = [float(stk) for stk in list(data.set_index('[STRIKE]').index)]
        results = [self.bridge.OptionLookup(stk, self.date, expiration) for stk in strikes]
        entries = [self.FindPosition(pos) for pos in results]
        aggregate = [(entries[i], results[i]) for i in range(len(entries)) if entries[i] != 0]
        self.EnterPositions(aggregate, expiration)

    def EnterPositions(self, _aggregate: list, _expiration: date):
        for position in _aggregate:
            match position[0]:
                case 1:
                    _call = Contract(self.root, _expiration, position[1], True, True)
                    _put = Contract(self.root, _expiration, position[1], False, False)
                    current = SEP(_call, _put, self.dte_threshold)
                    amount = current.Enter()
                    print(f"1: {amount}")
                    self.money += amount   # -= ?
                    self.positions.append(current)
                case -1:
                    _call = Contract(self.root, _expiration, position[1], True, False)
                    _put = Contract(self.root, _expiration, position[1], False, True)
                    current = SEP(_call, _put, self.dte_threshold)
                    amount = current.Enter()
                    print(f"-1: {amount}")
                    self.money += amount # -= ?
                    self.positions.append(current)
        print(f"\n\n{self.positions}\n{self.money}")

    def FindPosition(self, _position: list):
        current_spread = _position[0][CBid] - _position[0][PAsk]
        fair_spread = _position[0][Underlying] - _position[0][Strike]   # present value of strike
        spread_metric = float(format((current_spread / fair_spread), ".2f"))
        # print(f"{spread_metric}, current_spread: {current_spread}, fair_spread: {fair_spread}, strike: {_position[0][Strike]}, underlying: {_position[0][Underlying]}")

        if 1 + self.entry_threshold < spread_metric:
            print(f"entry short")
            return -1

        if 1 - self.entry_threshold > spread_metric:
            print(f"entry long")
            return 1

        return 0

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
        print(int(_case[Dte]))
        if _case[Dte] < self.dte_threshold:
            self.money -= _position.Exit()
            return True

        current_spread = _case[CBid] - _case[PAsk]
        fair_spread = _case[Underlying] - _case[Strike]  # present value of strike
        spread_metric = float(format((current_spread / (fair_spread + FloatingDepth)), ".2f"))
        if 1 - self.exit_threshold < spread_metric < 1 + self.exit_threshold:
            print(f"  >> position done {_case[Dte]}")
            self.money -= _position.Exit()
            result = True

        return result



if __name__ == '__main__':  # poc done
    year = 2019
    start = date(year, 1, 6)
    end = date(year + 1, 1, 6)
    app = PC_Spreader(start, end, year)
    app.Backtest()

    # b = Bridge('aapl', 2022, 2023)
    #
    # testing_date = date(2022, 2, 1)
    # testing_exp = date(2022, 3, 11)
    # exit_threshold = 0.05
    # entry_threshold = 2 * exit_threshold + 1
    # exit_threshold += 1
    # print(f"entry: {entry_threshold}, exit: {exit_threshold}")
    # result = b.OptionLookup(180, testing_date, testing_exp)
    # did_enter = False
    # for i in range(len(result)):
    #     current_spread = result[i][CBid] - result[i][PAsk]
    #     fair_spread = result[i][Underlying] - result[i][Strike]
    #     spread_metric = float(format((current_spread / fair_spread), ".2f"))
    #
    #     print(f"{spread_metric}, current_spread: {current_spread}, fair_spread: {fair_spread}")
    #
    #     if -exit_threshold < spread_metric < exit_threshold and did_enter:
    #         print(f"exiting position")
    #         did_enter = False
    #     if entry_threshold < spread_metric and not did_enter:
    #         print(f"entry short")
    #         did_enter = True
    #     elif -entry_threshold > spread_metric and not did_enter:
    #         print(f"entry long")
    #         did_enter = True
