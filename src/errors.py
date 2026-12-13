class AppError(Exception):
    pass


class ConfigSyntaxError(AppError):
    pass


class ConfigSemanticError(AppError):
    pass


class OutputError(AppError):
    pass
