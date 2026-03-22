from datetime import datetime
import re
from typing import Annotated

from fastapi import Depends, FastAPI, Header, Response
from pydantic import BaseModel, field_validator

app = FastAPI(title="Headers API v2")


class CommonHeaders(BaseModel):
    user_agent: str
    accept_language: str

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, value: str) -> str:
        if not value:
            raise ValueError("Accept-Language cannot be empty")

        pattern = (
            r"^[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})?"
            r"(\s*;\s*q\s*=\s*[0-9](\.[0-9]+)?)?"
            r"(\s*,\s*[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})?"
            r"(\s*;\s*q\s*=\s*[0-9](\.[0-9]+)?)?)*$"
        )

        if not re.match(pattern, value.strip()):
            raise ValueError(
                f"Invalid Accept-Language format: '{value}'. "
                f"Expected format like: 'en-US,en;q=0.9,es;q=0.8'"
            )
        return value


def get_common_headers(
    user_agent: Annotated[str, Header(...)],
    accept_language: Annotated[str, Header(...)],
) -> CommonHeaders:
    return CommonHeaders(
        user_agent=user_agent,
        accept_language=accept_language,
    )


@app.get("/headers")
async def get_headers(headers: CommonHeaders = Depends(get_common_headers)):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language,
    }


@app.get("/info")
async def get_info(
    response: Response,
    headers: CommonHeaders = Depends(get_common_headers),
):
    server_time = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    response.headers["X-Server-Time"] = server_time

    return {
        "message": "Welcome! Your headers were processed successfully.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language,
        },
    }


@app.get("/debug-headers")
async def debug_headers(headers: CommonHeaders = Depends(get_common_headers)):
    return {
        "model_dump": headers.model_dump(),
        "user_agent_type": type(headers.user_agent).__name__,
        "accept_language_type": type(headers.accept_language).__name__,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
