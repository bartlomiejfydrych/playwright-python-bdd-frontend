# `src/configuration/config.py` – wyjaśnienie linia po linii

## Po co jest ten plik?

To **jedno miejsce, z którego projekt pobiera konfigurację** (dane konta testowego). Testy nie mają loginu i hasła
wpisanych w kodzie, tylko wywołują np. `get_account_password()`.

```
zmienne systemowe ─┐
                   ├─► os.environ ─► _get_property...() ─► get_account_...()
plik .env ─────────┘
(zmienne systemowe mają pierwszeństwo)
```

---

## 1. Importy

```python
import os
```

Dostęp do funkcji systemu, tutaj do zmiennych środowiskowych (`os.environ`).

```python
from pathlib import Path
```

`Path` to wygodne, obiektowe operacje na ścieżkach, działające tak samo na Windows i Linux.

```python
from typing import Optional
```

`Optional[str]` znaczy „`str` albo `None`”. To to samo co `str | None`, którego użyłeś w `auth.py`.

```python
from dotenv import load_dotenv
```

Funkcja z biblioteki `python-dotenv` (jest w `requirements.txt`). Wczytuje plik `.env`.

---

## 2. Ścieżki

```python
_SRC_DIR = Path(__file__).resolve().parent.parent
```

| Fragment         | Wynik                            |
|------------------|----------------------------------|
| `__file__`       | ścieżka tego pliku               |
| `Path(...)`      | zamiana tekstu na obiekt ścieżki |
| `.resolve()`     | pełna, bezwzględna ścieżka       |
| `.parent`        | `src/configuration`              |
| `.parent.parent` | `src`                            |

```python
_PROJECT_ROOT_DIR = _SRC_DIR.parent
```

Katalog nad `src`, czyli główny katalog repo.

```python
_ENV_PATH = _PROJECT_ROOT_DIR / ".env"
```

Przy `Path` operator `/` **łączy ścieżki** (to nie dzielenie).

Dzięki temu `.env` zostanie znaleziony niezależnie od katalogu, z którego uruchomisz `pytest`. Znak `_` na początku nazw
oznacza „prywatne, do użytku w tym pliku”.

---

## 3. Wczytanie `.env`

```python
load_dotenv(dotenv_path=_ENV_PATH)
```

- Przepisuje wpisy `KLUCZ=wartość` z pliku do `os.environ`.
- Nie nadpisuje zmiennych, które już istnieją (domyślnie `override=False`).
- Brak pliku nie powoduje błędu, np. na CI, gdzie zmienne ustawia pipeline.
- Kod jest poza funkcją, więc wykonuje się **przy pierwszym imporcie** modułu.

---

## 4. `_get_property` – odczyt tekstu

```python
def _get_property(key: str, default_value: Optional[str] = None) -> str:
```

`key` to nazwa zmiennej. `default_value` to opcjonalna wartość zapasowa. Funkcja zawsze zwraca tekst albo zgłasza błąd.

```python
    value = os.environ.get(key)
```

`os.environ` działa jak słownik. `.get()` zwraca `None`, gdy klucza nie ma, zamiast zgłaszać `KeyError`.

```python
    if value is not None:
    return value.strip()
```

Jeśli zmienna istnieje, zwracamy ją bez białych znaków z początku i końca (`.strip()`). `return` kończy funkcję.

```python
    if default_value is not None:
    print(f"[WARNING] (CONFIG) Using default value for missing configuration key '{key}': {default_value}")
    return default_value
```

Brak zmiennej, ale jest wartość domyślna: wypisujemy ostrzeżenie i ją zwracamy.

```python
    raise RuntimeError(
    f"(CONFIG) Missing required configuration key: '{key}'. "
    f"Checked {{system environment}} and {{.env}} ({_ENV_PATH})."
)
```

- Brak i zmiennej, i wartości domyślnej, więc przerywamy czytelnym błędem.
- Dwa napisy obok siebie w nawiasie Python **skleja w jeden**.
- W f-stringu `{{` i `}}` dają zwykłe `{` i `}`, a `{_ENV_PATH}` podstawia wartość zmiennej.

---

## 5. `_get_optional_property` – pola opcjonalne

```python
def _get_optional_property(key: str) -> str:
    return os.environ.get(key, "").strip()
```

Drugi argument `.get()` to wartość zwracana, gdy klucza brak. Tutaj jest to pusty napis, bez błędu i ostrzeżenia.
Używane dla faxu, firmy i drugiej linii adresu.

---

## 6. `_get_property_bool` – wartości prawda/fałsz

Zmienne środowiskowe są **zawsze tekstem**. W dodatku `bool("false")` daje w Pythonie `True`, bo napis nie jest pusty.
Stąd osobna funkcja.

```python
def _get_property_bool(key: str, default_value: Optional[bool] = None) -> bool:
```

Zwraca prawdziwe `True` lub `False`.

```python
    raw = _get_property(key, None if default_value is None else str(default_value)).lower()
```

Od środka:

1. `None if default_value is None else str(default_value)` – brak wartości domyślnej zostaje `None`, a `True` staje się
   `"True"`.
2. `_get_property(...)` – odczyt tekstu.
3. `.lower()` – małe litery, więc `TRUE`, `True` i `true` działają tak samo.

```python
    if raw in ("true", "yes", "1"):
    return True
if raw in ("false", "no", "0"):
    return False
```

`in` sprawdza, czy tekst jest jednym z elementów krotki.

```python
    raise RuntimeError(f"(CONFIG) Invalid boolean value for key '{key}': {raw}. Allowed: true/false, yes/no, 1/0")
```

Każda inna wartość (np. literówka `ture`) to błąd, a nie ciche `False`.

---

## 7. Publiczne gettery

Wszystkie mają ten sam schemat:

```python
def get_account_first_name() -> str:  # nazwa bez "_" = do użytku na zewnątrz
    return _get_property("ACCOUNT_FIRST_NAME")  # pobranie konkretnego klucza
```

| Funkcja                    | Klucz w `.env`         | Rodzaj           |
|----------------------------|------------------------|------------------|
| `get_account_first_name`   | `ACCOUNT_FIRST_NAME`   | wymagane         |
| `get_account_last_name`    | `ACCOUNT_LAST_NAME`    | wymagane         |
| `get_account_e_mail`       | `ACCOUNT_E_MAIL`       | wymagane         |
| `get_account_telephone`    | `ACCOUNT_TELEPHONE`    | wymagane         |
| `get_account_fax`          | `ACCOUNT_FAX`          | opcjonalne       |
| `get_account_company`      | `ACCOUNT_COMPANY`      | opcjonalne       |
| `get_account_address_1`    | `ACCOUNT_ADDRESS_1`    | wymagane         |
| `get_account_address_2`    | `ACCOUNT_ADDRESS_2`    | opcjonalne       |
| `get_account_city`         | `ACCOUNT_CITY`         | wymagane         |
| `get_account_region_state` | `ACCOUNT_REGION_STATE` | wymagane         |
| `get_account_zip_code`     | `ACCOUNT_ZIP_CODE`     | wymagane         |
| `get_account_country`      | `ACCOUNT_COUNTRY`      | wymagane         |
| `get_account_login_name`   | `ACCOUNT_LOGIN_NAME`   | wymagane         |
| `get_account_password`     | `ACCOUNT_PASSWORD`     | wymagane         |
| `get_account_subscribe`    | `ACCOUNT_SUBSCRIBE`    | wymagane, `bool` |

Wartość jest odczytywana **w chwili wywołania gettera**, więc brak klucza wyjdzie dopiero w teście, który go potrzebuje.

---

## 8. Przykład użycia

```python
from src.configuration import config

config.get_account_password()

# albo
from src.configuration.config import get_account_password

get_account_password()
```

Oba style występują w Twoim repo i działają tak samo.

## 9. Na co uważać

- **Pusta wartość to nie brak.** Wpis `ACCOUNT_CITY=` zwróci `""` bez błędu, także dla pól wymaganych. Żeby to wyłapać,
  można zmienić warunek na `if value is not None and value.strip():` (wpłynie to na wszystkie pola czytane przez
  `_get_property`).
- **Ostrzeżenie wypisuje wartość domyślną.** Gdyby kiedyś była nią wartość poufna, trafi do logów.
- **`default_value` nie jest dziś używane przez żaden getter.** To zapas na przyszłość.