class ToolError(Exception):
    pass


class SourceError(ToolError):
    pass


class EncodeError(ToolError):
    pass


class BinaryError(ToolError):
    pass


class MachineError(ToolError):
    pass
