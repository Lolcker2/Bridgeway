from datetime import date


def datestrToInt(_str: str):
    return int(_str.replace('-', ''))


def DateToString(_date: date) -> str:
    return f"{_date.year}-{str(_date.month).zfill(2)}-{str(_date.day).zfill(2)}"


def StringToDate(_str: str) -> date:
    return date(int(_str[:4]), int(_str[5:7]), int(_str[8:]))


# for graphs
def DateToPoint(_date: date) -> int:    # need to change
    return int(str(datestrToInt(DateToString(_date)))[2:])
