# security.py
import asyncio

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_ph = PasswordHasher()  # one shared instance


async def pw_hasher(pw: str) -> str:
    return await asyncio.to_thread(_ph.hash, pw)


async def pw_verify(hashed: str, pw: str) -> bool:
    try:
        return await asyncio.to_thread(_ph.verify, hashed, pw)
    except VerifyMismatchError:
        return False


if __name__ == "__main__":
    hashed = asyncio.run(pw_hasher("password"))
    print(hashed)
    print(asyncio.run(pw_verify(hashed, "password")))
