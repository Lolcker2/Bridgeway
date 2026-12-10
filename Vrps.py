import numpy
from pandas.core.interchange.dataframe_protocol import DataFrame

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

        self.bridge = Bridge(self.root, _year, _year+1)
        self.position: list[Contract] = []
        self.holdings = None
        self.preferred_dte = 45
        self.dte_threshold = 21


    def NewCall(self, _data: DataFrame, _exp: date, _delta: float, _long:bool=True):
        data = self.bridge.ContractByDelta(_data, self.date, _exp, _delta, True, _over=False)
        return Contract(self.root, _exp, data, True, _long=_long)

    def CreatePosition(self):
        data, expiration = self.bridge.DataByDte(self.date, self.preferred_dte, True)
        print(f"\ndate: {self.date}\nexp: {expiration}")
        short = self.NewCall(data, expiration, 0.3, _long=False)
        long = self.NewCall(data, expiration, 0.1)

        print(f"underlying: {long.GetData()[Underlying]}, long: {long.GetData()[Strike]}, short: {short.GetData()[Strike]}")

        self.position = (long, short)
        self.BuyPosition()

    def BuyPosition(self, _entry:bool=True):
        cost = 0
        for position in self.position:
            cost += position.Enter() if _entry else position.Exit() # enter & exit handle short / long

        self.money += cost
        print(f"position {'entry' if _entry else 'exit'} cost is {cost}, total: {self.money}")
        self.DeltaHedge(_entry)

    def DeltaHedge(self, _entry:bool=True):
        self.holdings = 20 * self.position[0].GetData()[Underlying]
        print(f"hedging with {self.holdings}, pre hedged: {self.money}", sep='')
        self.money -= self.holdings if _entry else -1 * self.holdings
        print(f"post hedged: {self.money}")

    def ManagePosition(self):
        if self.position[0].GetData()[Dte] <= self.dte_threshold:
            print(f"21 dte, exiting position")
            self.BuyPosition(False)
            self.position = []
            self.CreatePosition()

    def Backtest(self):
        while 1:
            if self.date == self.end_date:  # 1 year has passed
                break

            if not self.position:
                self.CreatePosition()

            self.ManagePosition()

            for position in self.position:
                position.Step()



            self.date += timedelta(days=1)  # increment the date
        print(f"> money: {self.money}")



if __name__ == '__main__':  # poc done
    year = 2018
    start = date(year, 1, 6)
    end = date(year + 1, 1, 6)
    app = PC_Spreader(start, end, year)
    app.Backtest()
