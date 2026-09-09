# tests/test_redis.py

import os

import redis
from dotenv import load_dotenv

load_dotenv()

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    password=os.getenv("REDIS_PASSWORD"),
    decode_responses=True,
)

print("ping:", redis_client.ping())

redis_client.set("test:key", "hello redis")

print("value:", redis_client.get("test:key"))
