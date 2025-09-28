class EmailHasAlreadyTaken(Exception):
    pass


class WrongCredentials(Exception):
    pass


class InvalidSignature(Exception):
    pass


class TransactionAlreadyHandled(Exception):
    pass


class InvalidRefreshToken(Exception):
    pass


class OperationForYourself(Exception):
    pass


class CategoryDoesNotExist(Exception):
    pass


class PostNotFound(Exception):
    pass


class PostAlreadyExists(Exception):
    pass


class CategoryAlreadyExists(Exception):
    pass
