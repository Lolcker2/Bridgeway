from datetime import date, timedelta
from Utils.Contract import Contract


# Same Expiration Pair
class SEP:  # will be used to track strangles / straddles
    def __init__(self, _call: Contract, _put: Contract, _exp_offset: int = 0):
        self.expiration = _call.expiration - timedelta(days=_exp_offset)
        self.pair = [_call, _put]

    def Enter(self):
        return sum([item.Enter() for item in self.pair])

    def Exit(self):
        return sum([item.Exit() for item in self.pair])

    def HasExpired(self, _date: date):
        return self.expiration < _date

    def Step(self, _days: int = 1):
        self.pair[0].index += _days
        self.pair[1].index += _days

    def __repr__(self):
        return f"|[{self.expiration}]|"


# iron condor
class IC:  # will be used to track strangles / straddles
    def __init__(self, _short: SEP, _long: SEP, _exp_offset: int = 0):
        self.expiration = _short.expiration
        self.pair = [_short, _long]

    def HasExpired(self, _date: date):
        return self.expiration < _date

    def Step(self, _days: int = 1):
        self.pair[0].index += _days
        self.pair[1].index += _days

    def __repr__(self):
        return f"|[{self.expiration}]|"

