from .errors import MachineError

DEFAULT_SIZE = 4096


class DataMemory:
    def __init__(self, size=DEFAULT_SIZE):
        if size <= 0:
            raise MachineError("размер памяти данных должен быть "
                               "положительным")
        self._cells = [0] * size

    def __len__(self):
        return len(self._cells)

    def read(self, address):
        self._check(address)
        return self._cells[address]

    def write(self, address, value):
        self._check(address)
        self._cells[address] = value

    def segment(self, first, last):
        self._check(first)
        self._check(last)
        if first > last:
            raise MachineError("начало диапазона больше конца: %d > %d"
                               % (first, last))
        return [(address, self._cells[address])
                for address in range(first, last + 1)]

    def _check(self, address):
        if not isinstance(address, int) or address < 0:
            raise MachineError("недопустимый адрес памяти: %s" % address)
        if address >= len(self._cells):
            raise MachineError("обращение за пределы памяти данных: %d"
                               % address)


class CodeMemory:
    def __init__(self, data):
        self._data = bytes(data)

    def __len__(self):
        return len(self._data)

    @property
    def data(self):
        return self._data
