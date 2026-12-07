from fastapi import HTTPException, status


class SessionNotFoundError(HTTPException):
    def __init__(self, detail: str = "Game session not found or expired"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class SessionGameMismatchError(HTTPException):
    def __init__(self, detail: str = "Session does not belong to this game"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class TooManySessionsError(HTTPException):
    def __init__(self, detail: str = "Maximum active game sessions reached. Please try again later."):
        super().__init__(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)


class InvalidMoveError(HTTPException):
    def __init__(self, detail: str = "Invalid move"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
