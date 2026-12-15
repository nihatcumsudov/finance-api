import os
import secrets

from fastapi import Header, HTTPException, status


def get_expected_token() -> str:
    return os.getenv("API_TOKEN", "secret-token-123")


async def verify_token(x_token: str | None = Header(default=None)) -> None:
    """Dependency: reject the request with 401 if X-Token is missing or wrong."""
    if x_token is None or not secrets.compare_digest(
        x_token.encode(), get_expected_token().encode()
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Token header",
        )
