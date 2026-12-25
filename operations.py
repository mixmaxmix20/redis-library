from database import redis_connection
import json
import csv
from datetime import datetime

def log_operation(operation, client_id=None, item_id=None):
    entry = {
        "timestamp": datetime.now().isoformat(),
        "operation": operation,
        "client_id": client_id,
        "item_id": item_id
    }

    log = json.dumps(entry)
    redis_connection.rpush("library:operations", log)

def get_operations():
    logs = redis_connection.lrange("library:operations", 0, -1)
    json_logs = []

    for log in logs:
        json_logs.append(json.loads(log))

    return json_logs

def export_operations_to_csv(filename):
    operation_log = get_operations()
    columns = ["timestamp", "operation", "client_id", "item_id"]

    try:
        with open(filename, "x", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=columns)
            writer.writeheader()
            writer.writerows(operation_log)
            return True
        
    except FileExistsError:
        print("Plik już istnieje")
        return False

    except OSError:
        print("Nieoczekiwany błąd")
        return False