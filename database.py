from redis import Redis

redis_connection = Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

def initialize_database():
    redis_connection.setnx("library:name", "Biblioteka")
    redis_connection.setnx("library:borrow_limit", 3)
