# Biblioteka multimedialna – Redis

Konsolowy system obsługi biblioteki napisany w Pythonie, który przechowuje wszystkie dane bieżące w Redisie. Bibliotekarz rejestruje w nim klientów, materiały (książki, gazety, multimedia) i wypożyczenia, a na koniec dnia eksportuje historię operacji do pliku CSV.

Projekt powstał na studiach, w ramach przedmiotu NoSQL.

## Funkcje

- dodawanie i przeglądanie materiałów oraz klientów
- wypożyczenia i zwroty, z limitem 3 materiałów na klienta
- blokowanie i odblokowywanie klientów
- oznaczanie materiałów jako uszkodzone i przywracanie ich do obiegu
- historia operacji zmieniających dane
- zamknięcie dnia: kontrola zwrotów i eksport historii do CSV

## Uruchomienie

Wymagania: Python 3.10 lub nowszy oraz Redis dostępny pod adresem `localhost:6379`.

```bash
git clone https://github.com/mixmaxmix20/redis-library.git
cd redis-library
pip install -r requirements.txt
```

Redis można uruchomić na przykład w Dockerze:

```bash
docker run -d --name redis-library -p 6379:6379 redis
```

Start aplikacji:

```bash
python main.py
```

Adres i port Redisa ustawia się w pliku `database.py`.

## Model danych

| Klucz | Typ | Przeznaczenie |
|---|---|---|
| `library:name` | String | Nazwa biblioteki |
| `library:borrow_limit` | String | Limit wypożyczeń (domyślnie 3) |
| `library:next_client_id` | String | Licznik identyfikatorów klientów |
| `library:next_item_id` | String | Licznik identyfikatorów materiałów |
| `library:client:{id}` | Hash | Dane klienta |
| `library:item:{id}` | Hash | Dane materiału |
| `library:clients` | Set | Identyfikatory wszystkich klientów |
| `library:items` | Set | Identyfikatory wszystkich materiałów |
| `library:client:{id}:borrowed` | Set | Materiały wypożyczone przez klienta |
| `library:operations` | List | Historia operacji (wpisy JSON) |

Klient ma status `active` lub `blocked`, a materiał `available`, `borrowed` lub `damaged`.

Opis wszystkich przypadków użycia wraz z poleceniami Redis znajduje się w pliku [dokumentacja.pdf](dokumentacja.pdf).

## Zamknięcie dnia

Dzień można zamknąć dopiero po zwrocie wszystkich materiałów. Historia trafia do pliku `RRRR-MM-DD.csv` w bieżącym katalogu, po czym jest usuwana z Redisa. Klienci i materiały pozostają w bazie. Istniejący plik nie jest nadpisywany, więc dzień można zamknąć tylko raz na dobę.

## Struktura projektu

| Plik | Zawartość |
|---|---|
| `main.py` | Menu, walidacja danych wejściowych, zamknięcie dnia |
| `database.py` | Połączenie z Redisem i konfiguracja początkowa |
| `clients.py` | Klienci |
| `items.py` | Materiały |
| `loans.py` | Wypożyczenia i zwroty |
| `operations.py` | Historia operacji i eksport do CSV |
| `tests.py` | Skrypt sprawdzający działanie głównych funkcji |

## Skrypt testowy

```bash
python tests.py
```

Skrypt wypisuje wyniki kolejnych operacji. Po zakończeniu usuwa dane testowe z bazy.
