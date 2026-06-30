"""Custom exception classes for WebVault."""

from fastapi import HTTPException, status


class WebVaultException(HTTPException):
    """Base exception for WebVault."""

    def __init__(self, detail: str, status_code: int = 500):
        super().__init__(status_code=status_code, detail=detail)


class NotFoundException(WebVaultException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(
            detail=f"{resource} not found", status_code=status.HTTP_404_NOT_FOUND
        )


class UnauthorizedException(WebVaultException):
    def __init__(self, detail: str = "Authentication required"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class ForbiddenException(WebVaultException):
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)


class ConflictException(WebVaultException):
    def __init__(self, detail: str = "Resource already exists"):
        super().__init__(detail=detail, status_code=status.HTTP_409_CONFLICT)


class ValidationException(WebVaultException):
    def __init__(self, detail: str = "Validation error"):
        super().__init__(
            detail=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class QuotaExceededException(WebVaultException):
    def __init__(self, detail: str = "Crawl quota exceeded"):
        super().__init__(detail=detail, status_code=status.HTTP_429_TOO_MANY_REQUESTS)


class CrawlException(WebVaultException):
    def __init__(self, detail: str = "Crawl error"):
        super().__init__(
            detail=detail, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
