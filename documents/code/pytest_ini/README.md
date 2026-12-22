# `pytest.ini` – wyjaśnienie linia po linii

## Po co jest ten plik?

To **plik konfiguracyjny pytesta**. Pytest czyta go automatycznie na starcie i dzięki temu nie musisz za każdym razem
wpisywać długiej komendy. Zamiast tego:

```
pytest --gherkin-terminal-reporter -vv --alluredir=allure-results --clean-alluredir --tracing retain-on-failure ...
```

wystarczy samo:

```
pytest
```

Format to **INI**:

- `[pytest]` – nagłówek sekcji, bez niego pytest nie użyje pliku,
- `klucz = wartość` – ustawienie,
- `#` – komentarz,
- linie wcięte pod ustawieniem to **ciąg dalszy jego wartości** (ważne w `addopts` i `markers`).

> Uwaga: w Twoim bloku kodu stoi ` ```python `, ale to nie jest kod Pythona, tylko plik INI.

---

## 1. Nagłówek

```ini
[pytest]
```

Początek sekcji, w której pytest szuka ustawień.

---

## 2. SYSTEM CONFIGURATION

### `bdd_features_base_dir`

```ini
bdd_features_base_dir = tests/features
```

Ustawienie pluginu **pytest-bdd**: katalog bazowy, w którym szuka plików `.feature`. W plikach ze step-definicjami
możesz więc pisać samą nazwę pliku:

```python
scenarios("login.feature")  # zamiast "../features/login.feature"
```

### `testpaths`

```ini
testpaths = tests
```

Gdy uruchomisz `pytest` **bez wskazania ścieżki**, szuka testów tylko w `tests/`. Uruchomienie konkretnego pliku
(`pytest tests/steps/...`) działa jak zwykle. W `tests` są zarówno testy BDD (`steps`), jak i zwykłe
(`plain_playwright`), więc `pytest` uruchomi oba rodzaje.

### `addopts`

```ini
addopts = --gherkin-terminal-reporter -vv
          --alluredir=allure-results --clean-alluredir
          --tracing retain-on-failure --video retain-on-failure --screenshot only-on-failure
```

> W Twoim komentarzu jest literówka: `adopts`, a poprawnie **`addopts`** (w samym pliku nazwa jest dobra). Nazwa
> pochodzi od *add options*: pytest dokleja te flagi do **każdego** uruchomienia, tak jakbyś wpisał je ręcznie.

| Flaga                          | Skąd              | Co robi                                                                                                                         |
|--------------------------------|-------------------|---------------------------------------------------------------------------------------------------------------------------------|
| `--gherkin-terminal-reporter`  | pytest-bdd        | pokazuje w terminalu kroki Given/When/Then                                                                                      |
| `-vv`                          | pytest            | bardzo szczegółowe wyjście (pełne nazwy testów, pełne porównania przy błędach)                                                  |
| `--alluredir=allure-results`   | allure-pytest     | katalog na surowe wyniki dla raportu Allure                                                                                     |
| `--clean-alluredir`            | allure-pytest     | czyści ten katalog przed każdym uruchomieniem, więc raport nie miesza starych wyników z nowymi                                  |
| `--tracing retain-on-failure`  | pytest-playwright | zapisuje *trace* (nagranie krok po kroku do otwarcia w Trace Viewer), ale **zachowuje go tylko dla testów, które nie przeszły** |
| `--video retain-on-failure`    | pytest-playwright | nagrywa wideo, zostaje tylko po porażce                                                                                         |
| `--screenshot only-on-failure` | pytest-playwright | zrzut ekranu tylko po porażce                                                                                                   |

Wartość rozciąga się na trzy linie, bo kolejne linie są wcięte. Pliki z tracingu, wideo i screenshotów trafiają
domyślnie do katalogu `test-results` (jest w `.gitignore`).

### `pythonpath`

```ini
pythonpath = .
```

Dodaje katalog główny repo (`.` to katalog, w którym leży `pytest.ini`) do ścieżki, w której Python szuka modułów.
Dzięki temu działają importy w stylu `from src.pages.home_page import HomePage`, w tym także
`from src.api.auth import ...` i `from src.configuration import config`. Ustawienie wymaga pytesta 7 lub nowszego (masz
9.1.1).

### Zrzuty ekranu do testów wizualnych

```ini
playwright_visual_snapshots_path = tests/snapshots
```

Ustawienie pluginu `pytest-playwright-visual-snapshot`: gdzie leżą **wzorce** (*baseline*). Są w `tests/snapshots` i są
commitowane, bo test porównuje z nimi aktualny wygląd strony.

```ini
playwright_visual_snapshot_failures_path = snapshot_failures
```

Gdzie plugin zapisuje obrazy z nieudanych porównań (*actual*, *expected*, *diff*). Katalog jest w `.gitignore`, czyli
nie trafia do repo.

---

## 3. TESTS CONFIGURATION

### `markers`

```ini
markers =
    positive
    negative
    ...
```

Lista **własnych znaczników** (`@pytest.mark.nazwa`), jeden w linii. Rejestracja po co?

- Bez niej pytest przy każdym znaczniku wypisuje ostrzeżenie `PytestUnknownMarkWarning`.
- Lista pojawia się w `pytest --markers`.
- Pozwala wybierać testy: `pytest -m smoke`, `pytest -m "visual and not known_bug"`, `pytest -m "not e2e"`.

Znaczniki w Twoim pliku można podzielić na grupy:

| Grupa                | Znaczniki                                                                                                                            |
|----------------------|--------------------------------------------------------------------------------------------------------------------------------------|
| rodzaj scenariusza   | `positive`, `negative`, `validation`, `security`, `usability`                                                                        |
| zakres               | `smoke`, `e2e`, `visual`, `ui`, `navigation`                                                                                         |
| funkcja sklepu       | `wishlist`, `account_edit`, `account_password`, `address_book`, `contact_us`, `logout`, `review`, `product_tags`, `cart`, `purchase` |
| szczególne przypadki | `captcha`, `known_bug`                                                                                                               |

Sprawdziłem repo: **każdy znacznik użyty w testach jest zarejestrowany**. `xfail`, `parametrize` i `usefixtures` są
wbudowane w pytest, więc nie trzeba ich dodawać.

### `base_url`

```ini
base_url = https://automationteststore.com/
```

Adres sklepu. Ustawienie pochodzi z pluginu **pytest-base-url** (instaluje go pytest-playwright). Skutki:

- fixture `base_url` zwraca ten adres. Właśnie ją przekazujesz do `login_via_api(playwright, base_url)`,
- strony i konteksty Playwrighta rozwiązują ścieżki względne względem niego, więc `page.goto("/")` otwiera stronę
  główną.

Zmiana środowiska to zmiana jednej linii albo flaga `pytest --base-url https://inny-adres/`.

---

## 4. Jak to współgra z resztą repo

```
pytest
 ├─ czyta pytest.ini
 ├─ szuka testów w tests/
 ├─ ładuje importy z katalogu głównego (pythonpath)
 ├─ uruchamia z raportami: Allure, trace, wideo, screenshoty
 └─ base_url trafia do fixture i do login_via_api
```

## 5. Na co uważać

- **`--clean-alluredir` kasuje poprzednie wyniki.** Gdy uruchomisz tylko jeden test, w `allure-results` zostanie wynik
  tylko tego jednego testu. Chcąc zachować historię, usuń tę flagę lub generuj raport od razu po przebiegu.
- **Literówka w znaczniku nie jest błędem.** Nie ma `--strict-markers` w `addopts`, więc `@pytest.mark.smok` zadziała,
  tylko z ostrzeżeniem i bez wybrania go przez `-m smoke`. Po dodaniu `--strict-markers` pytest przerwałby od razu.
- **Wideo i trace spowalniają testy.** Nagrywanie odbywa się zawsze (przechowywane są tylko porażki). Jeśli testy zaczną
  być wolne, to pierwsi kandydaci do wyłączenia lokalnie, np. `pytest --video off --tracing off`.
- **Flagi z wiersza poleceń mają pierwszeństwo.** `addopts` jest dopisywane przed nimi, więc gdy podasz tę samą opcję
  ręcznie, wygrywa wartość z komendy.