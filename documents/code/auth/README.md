# `src/api/auth.py` – wyjaśnienie linia po linii

## Po co jest ten plik?

Loguje użytkownika do sklepu **bez otwierania strony logowania w przeglądarce**. Wysyła zwykłe żądania HTTP, a potem
oddaje „stan sesji” (przede wszystkim ciasteczka). Kontekst przeglądarki utworzony z tym stanem od razu jest zalogowany,
więc testy są szybsze i mniej podatne na błędy w UI.

```
GET  strona logowania   →  serwer daje ciasteczko sesji + HTML z ukrytymi tokenami
POST formularz          →  tokeny + login + hasło
sprawdzenie adresu URL  →  czy trafiliśmy na stronę konta?
storage_state()         →  zapis sesji  →  new_context(storage_state=...)
```

---

## 1. Importy

```python
import re
```

Moduł wyrażeń regularnych (*regex*). Służy do wyszukania tokenów w HTML.

```python
from playwright.sync_api import Playwright, StorageState
```

- `Playwright` – główny obiekt Playwrighta. Daje dostęp do przeglądarek oraz do `request`, czyli klienta HTTP.
- `StorageState` – typ opisujący zapisany stan sesji: słownik z kluczami `cookies` i `origins` (dane `localStorage`).
- `sync_api` – synchroniczna wersja Playwrighta (bez `async`/`await`).

```python
from src.configuration import config
```

Twój moduł konfiguracji. Czyta zmienne środowiskowe i plik `.env`, z niego pochodzą login i hasło.

## 2. Stałe

```python
LOGIN_PATH = "index.php?rt=account/login"
```

Względny adres strony logowania. Zostanie doklejony do `base_url` (`https://automationteststore.com/`). Ten sam adres
służy do `GET` i `POST`.

```python
ACCOUNT_PATH_FRAGMENT = "rt=account/account"
```

Fragment adresu strony „Moje konto”. Jego obecność po logowaniu oznacza sukces.

Nazwy WIELKIMI LITERAMI to w Pythonie umowne stałe.

---

## 3. Funkcja `_extract_hidden_value`

Wyciąga wartość ukrytego pola formularza, np.:

```html
<input type="hidden" name="csrftoken" value="abc123">
```

```python
def _extract_hidden_value(html: str, field_name: str) -> str:
```

- `def` – definicja funkcji.
- `_` na początku nazwy – „funkcja prywatna”, do użytku wewnątrz tego pliku (to konwencja, Python tego nie wymusza).
- `html: str` – cały kod strony jako tekst.
- `field_name: str` – nazwa szukanego pola.
- `-> str` – funkcja zwraca tekst.

```python
    # we are looking for the entire <input ...> tag, because the order of attributes can be arbitrary
```

Komentarz: najpierw szukamy całego tagu `<input ...>`, bo `name` i `value` mogą być w dowolnej kolejności.

```python
    tag = re.search(rf'<input[^>]*name="{field_name}"[^>]*>', html)
```

`re.search` szuka pierwszego dopasowania w `html`. Przedrostek `rf` łączy dwie rzeczy:

- `r` (*raw*) – ukośniki `\` nie są traktowane specjalnie,
- `f` (*f-string*) – `{field_name}` zostaje podmienione na wartość zmiennej.

| Fragment           | Znaczenie                                                      |
|--------------------|----------------------------------------------------------------|
| `<input`           | początek tagu                                                  |
| `[^>]*`            | dowolna liczba znaków innych niż `>` (nie wychodzimy poza tag) |
| `name="csrftoken"` | pole o tej nazwie                                              |
| `[^>]*`            | reszta atrybutów                                               |
| `>`                | koniec tagu                                                    |

Wynikiem jest obiekt dopasowania albo `None`.

```python
    if not tag:
    raise RuntimeError(f"Hidden field '{field_name}' not found on login page")
```

Jeśli tagu nie ma, funkcja przerywa działanie czytelnym błędem. Bez tego dostałbyś mało pomocny `AttributeError` kilka
linii dalej.

```python
    value = re.search(r'value="([^"]*)"', tag.group(0))
```

- `tag.group(0)` – cały znaleziony tag.
- `value="` – początek atrybutu.
- `([^"]*)` – **grupa** (nawiasy): wszystko do następnego cudzysłowu. To właśnie nas interesuje.
- `"` – zamykający cudzysłów.

```python
    if not value:
    raise RuntimeError(f"Hidden field '{field_name}' has no value")
```

Błąd, gdy tag nie ma atrybutu `value`. Pusty `value=""` przejdzie, bo dopasowanie istnieje.

```python
    return value.group(1)
```

`group(1)` to zawartość pierwszych nawiasów, czyli sam token, np. `abc123`.

---

## 4. Funkcja `login_via_api`

### Sygnatura

```python
def login_via_api(
        playwright: Playwright,
        base_url: str,
        login_name: str | None = None,
        password: str | None = None,
) -> StorageState:
```

- `playwright` – w testach dostarcza go fixture z `pytest-playwright`.
- `base_url` – adres sklepu (z `pytest.ini`).
- `login_name: str | None = None` – tekst **albo** `None`; domyślnie `None`, więc argument można pominąć (zapis `|`
  wymaga Pythona 3.10+).
- `password` – jak wyżej.
- `-> StorageState` – funkcja zwraca stan sesji.

### Docstring

```python
    """
    Logs in with plain HTTP requests and returns Playwright storage state.
    ...
    """
```

Opis funkcji widoczny w podpowiedziach IDE. Mówi, że bez argumentów używane jest konto z `.env`, a własne dane przydają
się np. do sprawdzenia, które hasło działa po jego zmianie.

### Utworzenie klienta HTTP

```python
    api = playwright.request.new_context(base_url=base_url)
```

Tworzy `APIRequestContext`, czyli klienta HTTP bez okna przeglądarki. Ważne: **pamięta ciasteczka między żądaniami**,
więc `GET` i `POST` należą do tej samej sesji.

```python
    try:
```

Początek bloku, po którym `finally` posprząta niezależnie od wyniku.

### Krok 1: pobranie strony logowania

```python
        html = api.get(LOGIN_PATH).text()
```

- `api.get(...)` – żądanie GET,
- `.text()` – treść odpowiedzi jako tekst (HTML).

### Krok 2: wysłanie formularza

```python
        response = api.post(
    LOGIN_PATH,
    multipart={
```

Żądanie POST pod ten sam adres. `multipart=` wysyła dane jako `multipart/form-data` (jeden z formatów wysyłania
formularzy). Wynik trafia do `response`.

```python
                "csrftoken": _extract_hidden_value(html, "csrftoken"),
"csrfinstance": _extract_hidden_value(html, "csrfinstance"),
```

Tokeny **CSRF**: zabezpieczenie przed wysyłaniem formularza z obcej strony. Serwer umieszcza je w HTML i oczekuje, że do
niego wrócą.

```python
                "loginname": login_name if login_name is not None else config.get_account_login_name(),
"password": password if password is not None else config.get_account_password(),
```

Wyrażenie warunkowe: `A if warunek else B`. Jeśli podałeś argument, zostanie użyty; jeśli nie, wartość pochodzi z
`.env`.

Dlaczego `is not None`, a nie `login_name or ...`? Przy `or` pusty napis `""` zostałby po cichu zastąpiony danymi z
`.env`. Tutaj zostanie naprawdę wysłany.

```python
            },
)
```

Zamknięcie słownika i wywołania `post`.

### Krok 3: czy logowanie się udało?

```python
        # If the data is invalid, the server returns a 200 and returns to the login page.
# So the status alone isn't enough. Upon success, we're redirected to account/account.
```

Przy złym haśle serwer też odpowiada kodem `200 OK`, tylko pokazuje ponownie formularz. Status nic więc nie mówi.

```python
        if ACCOUNT_PATH_FRAGMENT not in response.url:
    raise RuntimeError(f"API login failed, ended up on: {response.url}")
```

`response.url` to adres **końcowy, po przekierowaniach**. Jeśli nie zawiera `rt=account/account`, logowanie się nie
powiodło.

### Krok 4: zwrot sesji i sprzątanie

```python
        return api.storage_state()
```

Zwraca ciasteczka i resztę stanu jako słownik.

```python
    finally:
api.dispose()
```

`finally` wykonuje się **zawsze**: po sukcesie (także mimo `return`) i po wyjątku. `dispose()` zwalnia zasoby klienta.
Zwrócony wcześniej słownik zostaje nienaruszony.

---

## 5. Jak to jest używane w Twoim projekcie

W `tests/conftest.py`:

```python
self.state: StorageState = login_via_api(playwright, base_url)  # AuthSession, fixture o zakresie "session"
context = new_context(storage_state=auth_session.state)  # fixture logged_in_page
```

- Logowanie odbywa się raz, a każdy test dostaje **własny kontekst** z tym samym stanem.
- Testy wylogowania i zmiany hasła wywołują `login_via_api` także bezpośrednio.
- W testach zmiany hasła argument `password=` pozwala sprawdzić nowe hasło.

## 6. Na co uważać (nie są to błędy, które trzeba pilnie poprawiać)

- **Regex zakłada konkretny HTML.** Atrybuty w apostrofach (`name='csrftoken'`) nie zostaną znalezione. Parser HTML
  byłby odporniejszy, ale wymagałby dodatkowego kodu lub biblioteki.
- **`api.get` nie zgłasza wyjątku przy błędzie 404 czy 500.** Zobaczysz wtedy komunikat o braku pola `csrftoken`, choć
  przyczyną jest serwer.
- **`login_name`** nie jest obecnie przekazywany w żadnym wywołaniu w repo. Jest przydatny na przyszłość, np. do testu z
  innym kontem.