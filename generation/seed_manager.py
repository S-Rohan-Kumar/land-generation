import hashlib
import random

class SeedManager:
    def __init__(self, seed: str | int | None = None) -> None:
        if seed is None:
            self.raw_seed = str(random.randint(100_000, 999_999))
        else:
            self.raw_seed = str(seed)

    def derive_seed(self, salt: str = "world") -> int:
        payload = f"{self.raw_seed}:{salt}".encode("utf-8")
        digest = hashlib.sha256(payload).digest()
        return int.from_bytes(digest[:4], byteorder="big") & 0x7FFFFFFF