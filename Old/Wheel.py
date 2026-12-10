from Utils.DataBridge import Bridge
from datetime import date, timedelta
from Utils import StringToDate
from Utils.Contract import Contract
from Utils.Constants import *
import sys


class Collector:
    def __init__(self, _start: date, _end: date, _year):
        self.root = "AAPL"
        self.date = _start
        self.end_date = _end
        self.money = 100_000
        self.preferred_delta = 0.25
        self.contracts = 1
        self.bridge = Bridge(self.root, _year)
        self.expirations = self.bridge.get_expirations()
        self.last_put = 0
        self.SellCall = False

        self.exertion_intrinsic = 10
        self.exertion_dte = 20

    def was_exercised(self, _case: list, _call: bool):
        intrinsic = _case[Underlying] - _case[Strike] if _call else _case[Strike] - _case[Underlying]
        result = int(_case[Dte]) <= self.exertion_dte and intrinsic >= self.exertion_intrinsic  # early exe
        result = result or int(_case[Dte]) <= 2 and intrinsic > 0     # later exe
        if result:
            print(f"exercised {'call' if _call else 'put'} @ {_case[Strike]}")
        return result

    def should_assign(self, _option: Contract):
        pass
        # moving avg for puts, margin from put strike for call

    def new_call(self, _expiration: date):
        return Contract(self.root, _expiration, self.bridge.ContractByDelta(_expiration, self.date, self.preferred_delta))

    def new_put(self, _expiration: date):
        return Contract(self.root, _expiration, self.bridge.ContractByDelta(_expiration, self.date, -1*self.preferred_delta, False), False)

    # returns a tuple listing all the data along the lifespan of both the call and the put
    def create_position(self):
        expiration = self.bridge.GetNextExpiration(self.date + timedelta(20), self.expirations)  # get expiration
        put = self.new_put(expiration)
        self.run_position(put)

    def run_position(self, _option: Contract):
        # premium of first position
        self.money += self.contracts * 100 * _option.data[0][PAsk]
        while 1:  # for each case, manage private case

            if self.date >= self.end_date:
                print(f"money: {self.money}")
                return
            if self.date.day == 1:
                print(f"--------------------------- month: {self.date.month} ---------------------------")

            # manage private case
            did_expire = _option.expired()
            results = self.manage_private_case(_option.get_data(did_expire),  self.SellCall, did_expire)

            if results[0]:
                # print(f"old: {_option}, new: {results[1]}")
                _option = results[1]
                continue

            _option.index += 1

    def roll(self, _option_data: list, _call: bool = True):
        # if _call sell put, else sell call
        self.date = StringToDate(str(_option_data[Date]))

        if self.date + timedelta(days=3) >= self.end_date:
            print(f"ending")
            self.date = self.end_date
            return

        expiration = self.bridge.GetNextExpiration((self.date + timedelta(40)), self.expirations)  # get expiration
        print(f"new exp: {expiration}")
        option = self.new_put(_expiration=expiration) if _call else self.new_call(_expiration=expiration)
        self.SellCall = False if _call else True
        amount = self.contracts*100*option.data[0][PAsk] if _call else self.contracts*100*option.data[0][CAsk]
        print(f"amount: {amount}$")
        self.money += amount
        print(f"money: {int(self.money)}$")
        return option

    def manage_private_case(self, _case: list, _call: bool = True, _expired: bool = False):
        if _expired:
            print(f"expired")
            return True, self.roll(_case, not _call)
        # if assigned pay & roll with !_call
        self.date = StringToDate(str(_case[Date]))
        if self.was_exercised(_case, _call):

            if _call:
                if _case[Strike] <= self.last_put:
                    print(f"false exe")
                    self.money -= self.contracts*100*_case[CAsk]
                    return True, self.roll(_case, not _call)
            else:
                self.last_put = _case[Strike]

            self.money += self.contracts*100*_case[Strike] if _call else self.contracts*-100*_case[Strike]
            return True, self.roll(_case, _call)
        # if not assigned do nothing
        return False, None

    def start(self):
        self.create_position()


if __name__ == '__main__':
    # file_handler = open('wheel.txt', 'w')

    stdout = sys.stdout
    # sys.stdout = file_handler

    year = 2022
    start = date(year, 1, 6)
    end = date(year, 12, 31)

    app = Collector(start, end, year)
    app.start()

    # file_handler.close()  # 2020 call is below put. make call only above put + put with moving avg
    # maybe not call above put, bought @ 297, appl is 172 atm.
