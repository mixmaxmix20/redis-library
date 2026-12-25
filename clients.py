from database import redis_connection
from operations import log_operation

def generate_client_id():
    return redis_connection.incr("library:next_client_id")

def add_client(first_name, last_name, email):
    client_id = generate_client_id()
    
    redis_connection.hset(f"library:client:{client_id}", mapping={
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "status": "active"
    })
    redis_connection.sadd("library:clients", client_id)
    log_operation("ADD_CLIENT", client_id=client_id)
    return client_id

def get_client(client_id):
    return redis_connection.hgetall(f"library:client:{client_id}")

def client_exists(client_id):
    return redis_connection.exists(f"library:client:{client_id}") == 1

def is_client_active(client_id):
    return redis_connection.hget(f"library:client:{client_id}", "status") == "active"

def block_client(client_id):
    if not client_exists(client_id):
        print("Klient nie istnieje")
        return False
    
    redis_connection.hset(f"library:client:{client_id}", "status", "blocked")
    log_operation("BLOCK_CLIENT", client_id)
    return True

def unblock_client(client_id):
    if not client_exists(client_id):
        print("Klient nie istnieje")
        return False
    
    redis_connection.hset(f"library:client:{client_id}", "status", "active")
    log_operation("UNBLOCK_CLIENT", client_id)
    return True

def get_all_client_ids():
    return redis_connection.smembers("library:clients")