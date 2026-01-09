from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import random
import string
import redis


app = FastAPI()
redis_conn = redis.Redis(host='localhost', port=6379, decode_responses=True)

url_mapping = {}


class URLShortenRequest(BaseModel):
    long_url: str


def generate_short_code(length: int = 10) -> str:
    """Generates a random alphanumeric string for the short URL."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for i in range(length))


@app.post("/shorten")
async def shorten_url(request: URLShortenRequest):
    """
    Shortens a given long URL and stores the mapping.
    """
    long_url = request.long_url
    short_code = generate_short_code()

    # while short_code in url_mapping:
    #     short_code = generate_short_code()
    # url_mapping[short_code] = long_url

    short_url = f"http://localhost:8000/{short_code}"
    redis_conn.set(long_url, short_url)
    print(f"Short url {short_url} added to redis")

    return {"short_url": short_url}


@app.get("/{short_code}")
async def redirect_to_long_url(short_code: str):
    """
    Redirects to the original long URL based on the short code.
    """
    long_url = redis_conn.get(short_code)
    print("short_code: ", short_code)
    print("redis_conn.get(short_code): ", redis_conn.get(short_code))
    if not long_url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=long_url)
