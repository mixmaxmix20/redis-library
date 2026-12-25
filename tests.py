from database import redis_connection, initialize_database
from items import add_item, get_item, get_all_item_ids
from clients import add_client, client_exists, get_client, get_all_client_ids
from loans import borrow_item, get_borrowed_count, get_borrowed_items, return_item, has_returned_all_items, get_clients_with_borrowed_items, all_items_returned
from operations import get_operations
from main import close_day

def delete_test_data(client_id, item_id, operations_count):
    redis_connection.delete(
        f"library:client:{client_id}",
        f"library:client:{client_id}:borrowed",
        f"library:item:{item_id}"
    )
    redis_connection.srem("library:clients", client_id)
    redis_connection.srem("library:items", item_id)

    if operations_count == 0:
        redis_connection.delete("library:operations")
    else:
        redis_connection.ltrim("library:operations", 0, operations_count - 1)

def run_tests():
    print(redis_connection.ping())

    initialize_database()

    print(redis_connection.get("library:name"))
    print(redis_connection.get("library:borrow_limit"))

    operations_count = redis_connection.llen("library:operations")
    item_id = add_item("Dziady czesc I", "1860", "Adam Mickiewicz", "book")
    client_id = add_client("Jan", "Kowalski", "jan.kowalski@example.com")

    try:
        print(get_item(item_id))

        print(client_exists(client_id))
        print(get_client(client_id))

        print(borrow_item(client_id, item_id))
        print(get_item(item_id))
        print(get_borrowed_items(client_id))
        print(get_borrowed_count(client_id))

        print(return_item(client_id, item_id))
        print(has_returned_all_items(client_id))

        print(get_operations())

        print(get_all_client_ids())
        print(get_all_item_ids())

        print(get_clients_with_borrowed_items())
        print(all_items_returned())

        print(borrow_item(client_id, item_id))

        close_day()

        print(return_item(client_id, item_id))

    finally:
        delete_test_data(client_id, item_id, operations_count)

if __name__ == "__main__":
    run_tests()