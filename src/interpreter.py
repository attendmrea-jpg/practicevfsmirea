from .errors import MachineError
from .isa import (BINARY_LE, LOAD_CONST, READ_MEM, WRITE_MEM,
                  decode)


def run_load_const(memory, entry):
    memory.write(entry["C"], entry["B"])


def run_read_mem(memory, entry):
    address = memory.read(entry["D"]) + entry["B"]
    memory.write(entry["C"], memory.read(address))


def run_write_mem(memory, entry):
    memory.write(entry["C"], memory.read(entry["B"]))


def run_binary_le(memory, entry):
    first = memory.read(entry["D"])
    second = memory.read(entry["B"])
    target = memory.read(entry["C"])
    memory.write(target, int(first <= second))


HANDLERS = {
    LOAD_CONST: run_load_const,
    READ_MEM: run_read_mem,
    WRITE_MEM: run_write_mem,
    BINARY_LE: run_binary_le,
}


class Interpreter:
    def __init__(self, code, memory):
        self._code = code
        self._memory = memory
        self._counter = 0
        self._executed = 0
        self._trace = []

    @property
    def memory(self):
        return self._memory

    @property
    def executed(self):
        return self._executed

    @property
    def trace(self):
        return list(self._trace)

    def run(self):
        while self._counter < len(self._code):
            entry, size = decode(self._code.data, self._counter)
            self.execute_entry(entry)
            self._counter += size
        return self._executed

    def execute_entry(self, entry):
        handler = HANDLERS.get(entry["mnemonic"])
        if handler is None:
            raise MachineError("команда \"%s\" не поддерживается"
                               % entry["mnemonic"])
        handler(self._memory, entry)
        self._executed += 1
        self._trace.append(entry)
