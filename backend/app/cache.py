import os 
import json
import redis

REDIS_URL = os.getenv('REDIS_URL',"redis://localhost:6379/0")
DEFAULT_TTL_SECONDS = 300

redis_client = redis.Redis.from_url(REDIS_URL,decode_responses=True)


def cache_get(key:str):
    """Return the saved values or None of there isn't"""
    try:
        value = redis_client.get(key)
    except redis.RedisError:
        return None
    if value is None:
        return None
    return json.loads(value)


def cache_set(key:str,value,ttl:int=DEFAULT_TTL_SECONDS):
    """save a value that expires after ttl seconds"""
    try:
        redis_client.set(key,json.dumps(value),ex=ttl)
    except redis.RedisError:
        pass # redis is down skip saving

def cache_clear(prefix:str='analysis:') -> int:
    """Delete every saved value whose key starts with `prefix`. Returns how many."""
    delete = 0
    try:
        for key in redis_client.scan_iter(f"{prefix}*"):
            redis_client.delete(key)
            delete += 1
    except redis.RedisError:
        pass
    return delete
        

        