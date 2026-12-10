from Utils.DataBridge import Bridge
from datetime import date, timedelta
from Utils import StringToDate, DateToPoint
from Utils.Contract import Contract
from Utils.Constants import *
import sys


def debug_msg(_msg: str) -> None:
    sys.stdout = stdout
    print(_msg)
    sys.stdout = file_handler
    pass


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
        self.last = [0, 0]
        self.dlast = [0, 0]

    def new_call(self, _expiration: date):
        return Contract(self.root, _expiration, self.bridge.ContractByDelta(_expiration, self.date, self.preferred_delta))

    def new_put(self, _expiration: date):
        return Contract(self.root, _expiration, self.bridge.ContractByDelta(_expiration, self.date, -1*self.preferred_delta, False), False)

    # returns a tuple listing all the data along the lifespan of both the call and the put
    def create_position(self):
        expiration = self.bridge.GetNextExpiration(self.date + timedelta(20), self.expirations)  # get expiration
        call, put = self.new_call(expiration), self.new_put(expiration)
        self.run_position(call, put)

    def run_position(self, _call: Contract, _put: Contract):
        self.last = [_call.get_data()[CAsk], _put.get_data()[PAsk]]
        self.dlast = [_call.get_data()[CDelta], _put.get_data()[PDelta]]
        self.money += self.contracts * 100 * sum(self.last)  # add the premium

        print(f"{int(self.money)},{DateToPoint(self.date)}")
        prev_date = self.date

        while 1:  # for each case, manage private case

            if self.date >= self.end_date:
                return

            did_date_change = False
            did_call_expire = _call.expired()

            if did_call_expire or self.manage_private_case(_call.get_data()):   # rolling form the call side
                did_date_change = True
                debug_msg(f"rolling call expired: {did_call_expire}, call: {_call}")
                self.last[0] = _call.get_data()[CAsk]
                self.dlast[0] = _call.get_data()[CDelta]
                _call = self.roll(_call.get_data(did_call_expire))
                amount = self.contracts * 100 * _call.get_data()[CAsk]
                # print(f"amount: {amount}")
                self.money += amount

            did_put_expire = _put.expired()
            if did_put_expire or self.manage_private_case(_put.get_data(), False):  # rolling form the put side
                did_date_change = True
                debug_msg(f"rolling put expired: {did_put_expire}, put: {_put}")
                self.last[1] = _put.get_data()[PAsk]
                _put = self.roll(_put.get_data(did_put_expire), False)

                amount = self.contracts * 100 * _put.get_data()[PAsk]
                # print(f"amount: {amount}")
                self.money += amount

            if did_date_change and self.date > prev_date:
                print(f"{int(self.money)},{DateToPoint(self.date)}")
                prev_date = self.date

            _call.index += 1
            _put.index += 1

    def roll(self, _option_data: list, _call: bool = True):
        last = _option_data[CBid if _call else PBid]

        if _call:
            print(f"last: {self.last[0]}, current: {last}")
            self.last[0] = last
        else:
            print(f"last: {self.last[1]}, current: {last}")
            self.last[1] = last

        amount = self.contracts * 100 * last
        # print(f"amount negative: {amount}")
        self.money -= amount
        self.date = StringToDate(str(_option_data[Date]))
        expiration = self.bridge.GetNextExpiration((self.date + timedelta(40)), self.expirations)  # get expiration
        debug_msg(f'rolling call {_call} @ {self.date}, exp: {expiration}')
        return self.new_call(_expiration=expiration) if _call else self.new_put(_expiration=expiration)

    @staticmethod
    def manage_private_case(_case: list, _call: bool = True):
        return int(_case[Dte]) <= 20     # and abs(_case[CDelta if _call else PDelta]) >= 0.8

    def start(self):
        self.create_position()


if __name__ == '__main__':
    file_handler = open('DeltaRolling20.txt', 'w')

    # need to investigate 2020

    stdout = sys.stdout

    sys.stdout = file_handler

    year = 2020

    start = date(year, 1, 6)
    end = date(year, 12, 29)
    app = Collector(start, end, year)
    app.start()

    file_handler.close()
