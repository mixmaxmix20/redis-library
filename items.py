from database import redis_connection
from operations import log_operation

def generate_item_id():
    return redis_connection.incr("library:next_item_id")

def add_item(title, year, creator, item_type):
    item_id = generate_item_id()
    
    redis_connection.hset(f"library:item:{item_id}", mapping={
        "title": title,
        "year": year,
        "creator": creator,
        "type": item_type,
        "status": "available"
    })
    redis_connection.sadd("library:items", item_id)

    log_operation("ADD_ITEM", item_id=item_id)
    return item_id

def get_item(item_id):
    return redis_connection.hgetall(f"library:item:{item_id}")

def item_exists(item_id):
    return redis_connection.exists(f"library:item:{item_id}") == 1

def is_item_available(item_id):
    return redis_connection.hget(f"library:item:{item_id}", "status") == "available"

def is_item_damaged(item_id):
    return redis_connection.hget(f"library:item:{item_id}", "status") == "damaged"

def mark_item_as_damaged(item_id):
    if not item_exists(item_id):
        print("Materiał nie istnieje")
        return False

    if not is_item_available(item_id):
        print("Materiał nie jest dostępny")
        return False

    redis_connection.hset(f"library:item:{item_id}", "status", "damaged")
    log_operation("MARK_ITEM_AS_DAMAGED", item_id=item_id)
    return True

def repair_item(item_id):
    if not item_exists(item_id):    
        print("Materiał nie istnieje")
        return False
    
    if not is_item_damaged(item_id):
        print("Materiał nie jest uszkodzony")
        return False

    redis_connection.hset(f"library:item:{item_id}", "status", "available")
    log_operation("REPAIR_ITEM", item_id=item_id)
    return True

def get_all_item_ids():
    return redis_connection.smembers("library:items")