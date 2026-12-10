import os
from glob import glob
from os import walk, listdir

year = 2019
directory = r"C:\Users\Eyal\Downloads"
ticker = "aapl"
str_year = str(year)
sub_dirs = [_dir[0] for _dir in walk(directory)]
ticker_dirs = [_dir for _dir in sub_dirs if ticker in _dir and str_year in _dir]
ticker_dirs.sort()
final_string = ""
final_dir = r"C:\Users\Eyal\Coding\old\Locker Token\programs\V9"

for ticker_dir in ticker_dirs:

    filelist = listdir(ticker_dir)
    filelist.sort()

    for file in filelist:

        file = ticker_dir + '\\' + file
        print(f"file: {file}")

        with open(file, "r") as handler:
            if len(final_string):
                final_string += '\n'.join(handler.read().split('\n')[1:])
            else:
                final_string += handler.read()

if len(ticker_dirs) != 0:
    # open(f'DataBase/{ticker}-{str_year}.csv', 'x').close()
    with open(f'{final_dir}\\DataBase\\{ticker}-{str_year}.csv', 'w') as handler:
        string = ''.join(final_string.split(' ')).replace(',,', ',0.000000,')
        if ',,' in string:
            print(f"doing")
            string = string.replace(',,', ',0.000000,')
            print(f"{',,' in string}")
        print("writing")
        handler.write(string)

