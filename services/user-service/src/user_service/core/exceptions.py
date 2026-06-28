from fastapi import status


class AppError(Exception):
    def __init__(self, message: str, code: str = "internal_error", status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class DuplicateError(AppError):
    def __init__(self, field: str):
        super().__init__(
            message=f"{field} already exists",
            code="duplicate",
            status_code=status.HTTP_409_CONFLICT,
        )


class NotFoundError(AppError):
    def __init__(self, resource: str = "Resource"):
        super().__init__(
            message=f"{resource} not found",
            code="not_found",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class BusinessError(AppError):
    def __init__(self, message: str, code: str = "business_error"):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


class DatabaseError(AppError):
    def __init__(self, message: str = "Database error"):
        super().__init__(
            message=message,
            code="database_error",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


class ValidationError(AppError):
    def __init__(self, message: str, code: str = "validation_error"):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


class AuthenticationError(AppError):
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(
            message=message,
            code="unauthorized",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
