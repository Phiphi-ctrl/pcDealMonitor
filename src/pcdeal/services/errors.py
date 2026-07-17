class PcdealError(Exception):
    pass


class ValidationError(PcdealError):
    pass


class NotFoundError(PcdealError):
    pass
