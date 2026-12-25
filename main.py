from datetime import datetime
from operations import export_operations_to_csv, get_operations
from database import redis_connection, initialize_database
from loans import get_clients_with_borrowed_items, borrow_item, get_borrowed_items, return_item
from items import add_item, mark_item_as_damaged, get_all_item_ids, get_item, repair_item
from clients import block_client, unblock_client, get_client, get_all_client_ids, add_client, client_exists

def close_day():
    clients_with_borrowed_items = get_clients_with_borrowed_items()
    
    if clients_with_borrowed_items:
        print(clients_with_borrowed_items)
        return False

    filename = datetime.now().strftime("%Y-%m-%d")
    if export_operations_to_csv(filename + ".csv"):
        redis_connection.delete("library:operations")
        print("Dzień pomyślnie zamknięty")
        return True

    return False

def display_menu():
    print('''
========== BIBLIOTEKA ==========

1.  Dodaj materiał
2.  Wyświetl wszystkie materiały
3.  Zarejestruj klienta
4.  Wyświetl wszystkich klientów
5.  Wypożycz materiał
6.  Zwróć materiał
7.  Sprawdź wypożyczenia klienta
8.  Zablokuj klienta
9.  Odblokuj klienta
10. Oznacz materiał jako uszkodzony
11. Przywróć dostępność materiału
12. Wyświetl historię operacji
13. Sprawdź wszystkie zwroty
14. Zamknij dzień
0.  Wyjdź z programu

================================
Wybierz opcję:''')

def main():
    initialize_database()
    while True:
        display_menu()
        option = input()

        match option:
            case "1":
                title = input_non_empty("Podaj tytuł: ")
                year = input_positive_int("Podaj rok: ")
                creator = input_non_empty("Podaj autora: ")
                item_type = input_non_empty("Podaj rodzaj: ")
                item_id = add_item(title, year, creator, item_type)
                if item_id:
                    print("Dodano materiał")
                    print(f"id: {item_id}")

            case "2":
                items = get_all_item_ids()
                if not items:
                    print("Brak materiałów do wyświetlenia")
                else:
                    for item in items:
                        print(f"{item}: {get_item(item)}")

            case "3":
                first_name = input_non_empty("Podaj imię: ")
                last_name = input_non_empty("Podaj nazwisko: ")
                email = input_email("Podaj email: ")
                client_id = add_client(first_name, last_name, email)
                if client_id:
                    print("Dodano użytkownika")
                    print(f"id: {client_id}")

            case "4":
                clients = get_all_client_ids()
                if not clients:
                    print("Brak klientów do wyświetlenia")
                else:
                    for client in clients:
                        print(f"{client}: {get_client(client)}")
                
            case "5":
                client_id = input_positive_int("Podaj numer id klienta: ")
                item_id = input_positive_int("Podaj numer id materiału: ")
                if borrow_item(client_id, item_id):
                    print("Wypożyczono materiał")

            case "6":
                client_id = input_positive_int("Podaj numer id klienta: ")
                item_id = input_positive_int("Podaj numer id materiału: ")
                if return_item(client_id, item_id):
                    print("Zwrócono materiał")

            case "7":
                client_id = input_positive_int("Podaj numer id klienta: ")
                if not client_exists(client_id):
                    print("Klient nie istnieje")
                else:
                    borrowed_items = get_borrowed_items(client_id)
                    if not borrowed_items:
                        print("Klient nie ma wypożyczeń")
                    else:
                        for item in borrowed_items:
                            print(f"{item}: {get_item(item)}")

            case "8":
                client_id = input_positive_int("Podaj numer id klienta: ")
                if block_client(client_id):
                    print("Zablokowano klienta")

            case "9":
                client_id = input_positive_int("Podaj numer id klienta: ")
                if unblock_client(client_id):
                    print("Odblokowano klienta")

            case "10":
                item_id = input_positive_int("Podaj numer id materiału: ")
                if mark_item_as_damaged(item_id):
                    print("Oznaczono materiał jako uszkodzony")

            case "11":
                item_id = input_positive_int("Podaj numer id materiału: ")
                if repair_item(item_id):
                    print("Przywrócono dostępność materiału")

            case "12":
                logs = get_operations()

                if not logs:
                    print("Brak historii do wyświetlenia")
                else:
                    for log in logs:
                        print(log)

            case "13":
                clients_with_borrowed_items = get_clients_with_borrowed_items()

                if not clients_with_borrowed_items:
                    print("Wszystkie materiały zostały zwrócone")
                else:
                    print("Nie wszystkie materiały zostały zwrócone")
                    for client in clients_with_borrowed_items:
                        print(f"{client}: {get_client(client)}")
                        borrowed_items = get_borrowed_items(client)
                        for item in borrowed_items:
                            print(f"{item}: {get_item(item)}")

            case "14":
                if close_day():
                    break

            case "0":
                break

            case _:
                print("Nieprawidłowa opcja")

def input_non_empty(prompt):
    while True:
        data = input(prompt).strip()

        if not data:
            print("Pole nie może być puste")
            continue

        return data
        
def input_positive_int(prompt):
    while True:
        number = input(prompt).strip()
        try:
            number = int(number)
        except ValueError:
            print("Nieprawidłowa liczba")
            continue

        if number <= 0:
            print("Liczba nie jest dodatnia")
            continue

        return number

def input_email(prompt):
    while True:
        email = input(prompt).strip()
        
        if email.count('@') != 1:
            print("Niepoprawny email")
            continue

        if email.startswith("@"):
            print("Niepoprawny email")
            continue

        local, domain = email.split('@')
        if '.' not in domain:
            print("Niepoprawny email")
            continue

        if domain.startswith('.') or domain.endswith('.'):
            print("Niepoprawny email")
            continue

        if any(char.isspace() for char in email):
            print("Niepoprawny email")
            continue

        return email

if __name__ == "__main__":
    main()