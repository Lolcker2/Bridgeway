from Utils.Dates import DateToString, datestrToInt
from Utils.Constants import *
from datetime import date


class Contract:
    def __init__(self, _root: str, _expiration: date, _data: list, _call: bool = True, _long: bool = False):
        self.root = _root
        self.data = _data
        self.strike = _data[0][Strike]
        self.expiration = _expiration
        self.isCall = _call
        self.index = 0
        self.isLong = _long
        self.right = 'C' if _call else 'P'

    def __str__(self):
        return f'{self.root}{datestrToInt(DateToString(self.expiration))}{self.right}{int(self.strike*1000)}'

    def copy(self):
        return Contract(self.root, self.expiration, self.data, self.isCall)

    def GetData(self):
        return self.data[-1] if self.HasExpired() else self.data[self.index]

    def HasExpired(self):
        return len(self.data) <= self.index

    def Exit(self):
        return self.Close() if self.isLong else (-self.Open())

    def Enter(self):
        return (-self.Open()) if self.isLong else self.Close()

    def Close(self): # sell
        return 100 * self.GetData()[CBid if self.isCall else PBid]

    def Open(self): # buy
        return 100 * self.GetData()[CAsk if self.isCall else PAsk]


    def Step(self, _days: int = 1):
        self.index += _days
