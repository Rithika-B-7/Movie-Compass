class AppError(Exception):
    """Base class for domain errors the API layer knows how to translate
    into HTTP responses."""


class EmailAlreadyRegisteredError(AppError):
    pass


class InvalidCredentialsError(AppError):
    pass


class InvalidTokenError(AppError):
    pass


class UserNotFoundError(AppError):
    pass
