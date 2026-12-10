import matplotlib.pyplot as plt
from Smooth import smooth
def read_file(_name: str):
    return_a = []
    return_b = []
    for item in open(_name, 'r').read().split('\n'):
        if item == '':
            break

        item_list = item.split(',')
        return_a.append(int(item_list[0]))
        return_b.append(int(item_list[1]))
    return return_a, return_b


if __name__ == '__main__':
    plt.suptitle("Premium collected")
    plt.style.use('fivethirtyeight')

    data, counter = read_file('DeltaRolling21.txt')
    data = [float((item - 100_000) / 1_000) for item in data]
    plt.plot(counter, smooth(data, 1), color="green", linewidth=2)

    data2, counter2 = read_file('DeltaRolling20.txt')
    data2 = [float((item - 100_000) / 1_000) for item in data2]

    plt.plot(counter2, smooth(data2, 1), color="blue", linewidth=2)

    plt.xlabel("Date")
    plt.ylabel("Money")
    plt.show()

# need to sort by date not index
# after smoothing both graphs, do a linear regression, and match the 2 lines
