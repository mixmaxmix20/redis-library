from database import redis_connection
from clients import client_exists, is_client_active, get_all_client_ids
from items import item_exists, is_item_available
from operations import log_operation

def get_borrowed_items(client_id):
    return redis_connection.smembers(f"library:client:{client_id}:borrowed")

def get_borrowed_count(client_id):
    return redis_connection.scard(f"library:client:{client_id}:borrowed")

def has_borrowed_item(client_id, item_id):
    return redis_connection.sismember(f"library:client:{client_id}:borrowed", item_id)

def has_reached_borrow_limit(client_id):
    return get_borrowed_count(client_id) >= int(redis_connection.get("library:borrow_limit"))

def borrow_item(client_id, item_id):
    if not client_exists(client_id):
        print("Klient nie istnieje")
        return False
    
    if not item_exists(item_id):
        print("Materiał nie istnieje")
        return False
        
    if not is_client_active(client_id):
        print("Klient jest zablokowany")
        return False
        
    if not is_item_available(item_id):
        print("Materiał nie jest dostępny")
        return False
    
    if has_reached_borrow_limit(client_id):
        print("Klient osiągnął limit wypożyczeń")
        return False

    redis_connection.hset(f"library:item:{item_id}", "status", "borrowed")
    redis_connection.sadd(f"library:client:{client_id}:borrowed", item_id)
    log_operation("BORROW_ITEM", client_id, item_id)
    return True

def return_item(client_id, item_id):
    if not client_exists(client_id):
        print("Klient nie istnieje")
        return False

    if not item_exists(item_id):
        print("Materiał nie istnieje")
        return False

    if not has_borrowed_item(client_id, item_id):
        print("Ten klient nie wypożyczył tego materiału")
        return False

    redis_connection.hset(f"library:item:{item_id}", "status", "available")
    redis_connection.srem(f"library:client:{client_id}:borrowed", item_id)
    log_operation("RETURN_ITEM", client_id, item_id)
    return True

def has_returned_all_items(client_id):
    return client_exists(client_id) and get_borrowed_count(client_id) == 0

def get_clients_with_borrowed_items():
    clients_with_borrowed_items = []
    client_ids = get_all_client_ids()

    for client_id in client_ids:
        if not has_returned_all_items(client_id):
            clients_with_borrowed_items.append(client_id)

    return clients_with_borrowed_items

def all_items_returned():
    return not get_clients_with_borrowed_items()