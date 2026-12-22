# `tests/conftest.py` – wyjaśnienie linia po linii

## Po co jest ten plik?

`conftest.py` to specjalny plik pytesta. Pytest ładuje go **automatycznie**, a wszystko, co w nim zdefiniujesz
(fixture'y, hooki), jest dostępne dla testów w tym katalogu i podkatalogach. Nie trzeba go nigdzie importować.

Twój plik robi cztery rzeczy:

| Część                          | Zadanie                                                                      |
|--------------------------------|------------------------------------------------------------------------------|
| fixture'y przeglądarki i sesji | okno 1920×1080, jedno logowanie przez API, zalogowana strona w każdym teście |
| `known_bug`                    | oznacza scenariusze ze znanym błędem sklepu jako „oczekiwana porażka”        |
| załączniki Allure              | dokleja do raportu trace, wideo i screenshoty z nieudanych testów            |
| podsumowanie                   | zapisuje dane środowiska i generuje raport HTML                              |

---

## 1. Importy

```python
import platform
import shutil
import subprocess
from pathlib import Path
```

- `platform` – informacje o systemie i wersji Pythona (do raportu),
- `shutil` – operacje na plikach (usuwanie katalogu, szukanie programu w systemie),
- `subprocess` – uruchamianie zewnętrznych programów (tu: Allure CLI),
- `Path` – ścieżki jako obiekty.

```python
import allure
import pytest
from allure_commons.types import AttachmentType
```

- `allure` – dodawanie załączników do raportu,
- `pytest` – tu głównie typy i markery,
- `AttachmentType` – typy załączników (PNG, WEBM, ZIP).

```python
from playwright.sync_api import Page, Playwright, StorageState
```

Typy Playwrighta, używane głównie do podpowiedzi typów.

```python
from src.api.auth import login_via_api
from tests.allure_plain_reporter import PlainTestAllureReporter
```

- `login_via_api` – logowanie przez API (wyjaśnione wcześniej),
- `PlainTestAllureReporter` – Twój mały plugin, który wpisuje zwykłe (nie-BDD) testy do raportu Allure.

---

## 2. Stała ze ścieżką do plików `.feature`

```python
FEATURES_DIR = Path(__file__).resolve().parent / "features"
```

`Path(__file__).resolve().parent` to katalog `tests/`, a po dołożeniu `/ "features"` mamy `tests/features`. Pliki ze
step-definicjami używają tego tak:

```python
from tests.conftest import FEATURES_DIR

scenarios(str(FEATURES_DIR / "login.feature"))
```

Jest to **ścieżka bezwzględna**, więc nie zależy od `bdd_features_base_dir` z `pytest.ini` ani od katalogu, z którego
uruchamiasz testy.

---

## 3. Rejestracja własnego pluginu

```python
def pytest_configure(config: pytest.Config) -> None:
```

Funkcja o nazwie zaczynającej się od `pytest_` w `conftest.py` to **hook**: pytest sam ją wywoła w odpowiednim momencie.
`pytest_configure` działa raz, na samym starcie, po wczytaniu konfiguracji. `-> None` oznacza, że nic nie zwraca.

```python
    config.pluginmanager.register(PlainTestAllureReporter(config), "allure-plain-tests")
```

Tworzy obiekt pluginu i rejestruje go w menedżerze pluginów pod nazwą `"allure-plain-tests"`. Od tej chwili jego hooki
działają tak samo jak hooki z `conftest.py`. Po co? `allure-pytest-bdd` tworzy wynik tylko dla scenariuszy BDD, a ten
plugin robi to samo dla zwykłych testów z `tests/plain_playwright`.

---

## 4. Rozmiar okna przeglądarki

```python
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
```

- `@pytest.fixture` oznacza funkcję jako fixture, czyli przygotowanie czegoś dla testu.
- `scope="session"` – tworzona **raz** na całe uruchomienie.
- `browser_context_args` istnieje już w pytest-playwright. **Nadpisujesz fixture o tej samej nazwie**, a jej parametr
  dostaje wartość z oryginału.

```python
    return {**browser_context_args, "viewport": {"width": 1920, "height": 1080}}
```

`{**stary, "klucz": nowy}` to nowy słownik: wszystkie dotychczasowe ustawienia plus (lub z nadpisanym) `viewport`. Stały
rozmiar okna daje zrzuty ekranu zawsze o tych samych wymiarach, co ma znaczenie w testach wizualnych.

---

## 5. Klasa `AuthSession`

```python
class AuthSession:
    """..."""
```

Obiekt przechowujący stan zalogowania, współdzielony przez wszystkie testy. Komentarz wyjaśnia powód: wylogowanie w
`test_logout` może po stronie serwera unieważnić sesję, którą używają inne testy. Dlatego jest metoda `refresh()`.

```python
    def __init__(self, playwright: Playwright, base_url: str):
    self._playwright = playwright
    self._base_url = base_url
    self.state: StorageState = login_via_api(playwright, base_url)
```

- `__init__` – konstruktor, wywoływany przy tworzeniu obiektu,
- `self` – sam obiekt; `self._playwright` to jego pole (pod `_` oznacza „prywatne”),
- zapamiętujemy `playwright` i `base_url`, żeby móc zalogować się ponownie,
- **od razu logujemy się przez API** i zapisujemy wynik w `self.state`. Logowanie odbywa się więc w momencie utworzenia
  obiektu.

```python
    def refresh(self) -> None:
    self.state = login_via_api(self._playwright, self._base_url)
```

Loguje ponownie i podmienia stan. Kolejne testy dostają świeżą sesję.

---

## 6. Fixture `auth_session`

```python
@pytest.fixture(scope="session")
def auth_session(playwright: Playwright, base_url: str) -> AuthSession:
    return AuthSession(playwright, base_url)
```

Fixture dostaje `playwright` (z pytest-playwright) i `base_url` (z `pytest.ini`) **przez nazwy parametrów**. Zakres
`session` oznacza jedno logowanie na całe uruchomienie.

---

## 7. Fixture `logged_in_page`

```python
@pytest.fixture
def logged_in_page(new_context, auth_session: AuthSession) -> Page:
```

Bez `scope` fixture jest tworzona **od nowa dla każdego testu**. `new_context` to fixture-funkcja z pytest-playwright,
która tworzy kontekst przeglądarki (izolowany „profil”).

```python
    context = new_context(storage_state=auth_session.state)
return context.new_page()
```

- Kontekst startuje z zapisanymi ciasteczkami, więc jest już zalogowany.
- `new_page()` otwiera w nim nową kartę, która trafia do testu.

Komentarz w kodzie tłumaczy, dlaczego `new_context`, a nie `browser.new_context`: wtedy działają `--tracing`, `--video`,
`--screenshot`, `base_url`, a kontekst jest sam zamykany po teście.

---

## 8. Znacznik `known_bug`

```python
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
```

Hook wywoływany **po zebraniu wszystkich testów**, przed ich uruchomieniem. `items` to lista wszystkich testów.

```python
    for item in items:
    if item.get_closest_marker("known_bug"):
```

Dla każdego testu sprawdza, czy ma znacznik `known_bug` (na funkcji, klasie lub module, `get_closest_marker` szuka od
najbliższego).

```python
            item.add_marker(pytest.mark.xfail(
    reason="...",
    strict=True,
    raises=AssertionError,
))
```

Dodaje takiemu testowi znacznik `xfail` („spodziewana porażka”):

| Parametr                | Znaczenie                                                                                                           |
|-------------------------|---------------------------------------------------------------------------------------------------------------------|
| `reason`                | opis w raporcie                                                                                                     |
| `strict=True`           | gdy test **nagle przejdzie** (XPASS), pytest zgłasza błąd. To sygnał, że sklep naprawił błąd i trzeba usunąć tag    |
| `raises=AssertionError` | tylko porażka asercji liczy się jako „znany błąd”. Timeout, brak elementu czy literówka dalej będą zwykłymi błędami |

Dzięki temu scenariusz opisuje **poprawne** zachowanie, a raport pokazuje go jako „xfail”, nie jako czerwony.

---

## 9. Region ALLURE REPORT

### Stałe

```python
ALLURE_RESULTS_DIR = Path("allure-results")
ALLURE_REPORT_DIR = Path("allure-report")
```

Katalog z surowymi wynikami (musi się zgadzać z `--alluredir` w `pytest.ini`) i katalog z gotowym raportem HTML. To
ścieżki **względne**, liczone od katalogu, z którego uruchamiasz `pytest`.

```python
ATTACHMENT_TYPES = {
    ".png": AttachmentType.PNG,
    ".webm": AttachmentType.WEBM,
    ".zip": AttachmentType.ZIP,
}
```

Słownik: rozszerzenie pliku → typ załącznika w Allure. Screenshot to `.png`, wideo `.webm`, trace Playwrighta `.zip`
(otwierasz go przez `playwright show-trace`). Pliki o innych rozszerzeniach są pomijane.

```python
_FILES_BEFORE_TEST = pytest.StashKey[set[Path]]()
```

Klucz do „schowka” (`stash`) na obiekcie testu. Pozwala bezpiecznie przypiąć do testu dowolne dane. `[set[Path]]` mówi,
że będzie tam zbiór ścieżek.

### Funkcje pomocnicze

```python
def _artifact_dirs(config: pytest.Config) -> list[Path]:
    return [
        Path(config.getoption("--output")),
        Path(config.getini("playwright_visual_snapshot_failures_path")),
    ]
```

Lista dwóch katalogów, w których powstają pliki do załączenia:

1. `--output` – katalog pytest-playwright (domyślnie `test-results`): screenshoty, wideo, trace,
2. katalog z obrazami z nieudanych porównań wizualnych (`snapshot_failures` z `pytest.ini`).

```python
def _list_files(directories: list[Path]) -> set[Path]:
    return {path for directory in directories if directory.exists() for path in directory.rglob("*") if path.is_file()}
```

Zbiór wszystkich plików w podanych katalogach. Czytając po kolei: dla każdego katalogu, który istnieje, dla każdego
elementu znalezionego rekurencyjnie (`rglob("*")`), jeśli to plik. Zbiór (`set`) pozwala potem łatwo odjąć jeden od
drugiego.

### Czyszczenie starego raportu

```python
def pytest_sessionstart(session: pytest.Session) -> None:
    if not session.config.option.collectonly:
        shutil.rmtree(ALLURE_REPORT_DIR, ignore_errors=True)
```

Hook wykonuje się na początku sesji. Usuwa stary `allure-report` (pomija to przy `--collect-only`, kiedy testy tylko się
zbiera). `ignore_errors=True` oznacza brak błędu, gdy katalogu nie ma. Dzięki temu stary raport nie pomyli się z nowym.
`allure-results` czyści sam Allure.

### Zapamiętanie plików przed testem

```python
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_setup(item: pytest.Item):
    item.stash[_FILES_BEFORE_TEST] = _list_files(_artifact_dirs(item.config))
    yield
```

- `hookwrapper=True` – funkcja **owija** wykonanie hooka: kod przed `yield` działa przed przygotowaniem testu, a po
  `yield` (tu: nic) po nim,
- zapisuje w schowku testu listę plików istniejących **przed** testem.

### Dołączanie nowych plików po teście

```python
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item: pytest.Item):
    yield
```

Tu kod z `yield` na początku: najpierw wykonuje się sprzątanie testu (Playwright zamyka kontekst i **dopiero wtedy
zapisuje** trace, wideo i screenshot), a potem nasz kod.

```python
    before = item.stash.get(_FILES_BEFORE_TEST, set())
for path in sorted(_list_files(_artifact_dirs(item.config)) - before):
```

- `stash.get(klucz, domyślna)` pobiera zapisany zbiór (albo pusty, jeśli go nie ma),
- `po - przed` to różnica zbiorów, czyli **tylko pliki, które powstały w trakcie tego testu**,
- `sorted` daje stałą kolejność.

```python
        if path.suffix in ATTACHMENT_TYPES:
    allure.attach.file(
        str(path),
        name=path.name,
        attachment_type=ATTACHMENT_TYPES[path.suffix],
        extension=path.suffix.lstrip("."),
    )
```

Jeśli rozszerzenie jest na liście, plik trafia do raportu: ścieżka, nazwa, typ i rozszerzenie bez kropki (`.png` →
`png`). Dla testów zakończonych sukcesem nic nie ma do dodania, bo `retain-on-failure` usuwa pliki.

### Podsumowanie na końcu uruchomienia

```python
def pytest_terminal_summary(terminalreporter, config: pytest.Config) -> None:
```

Hook wywoływany na końcu, gdy pytest drukuje podsumowanie. Komentarz podaje powód: w `sessionfinish` pytest jeszcze
przechwytuje wyjście, więc nic by nie było widać. Tu piszemy przez `terminalreporter`.

```python
    if config.option.collectonly or not ALLURE_RESULTS_DIR.exists():
    return
```

Nie ma sensu robić raportu przy samym zbieraniu testów albo gdy nie powstał katalog wyników. `return` kończy funkcję.

```python
    ALLURE_RESULTS_DIR.joinpath("environment.properties").write_text(
    "\n".join([
        f"Base_URL={config.getini('base_url')}",
        f"Browser={', '.join(config.getoption('--browser') or ['chromium'])}",
        f"Python={platform.python_version()}",
        f"OS={platform.platform()}",
    ]) + "\n",
    encoding="utf-8",
)
```

Tworzy plik `environment.properties`, który Allure pokazuje w raporcie jako sekcję „Environment”. `"\n".join([...])`
skleja linie, a `+ "\n"` dodaje znak końca linii. Wartości:

- `Base_URL` z `pytest.ini`,
- `Browser` – lista z `--browser` (a gdy jej nie podałeś, `or ['chromium']` daje domyślną),
- wersja Pythona i system.

```python
    allure_cli = shutil.which("allure")
if allure_cli is None:
    terminalreporter.write_line(f"Allure CLI not found - ...", yellow=True)
    return
```

`shutil.which` szuka programu `allure` w `PATH`. Jeśli go brak, wypisuje żółtą wskazówkę z gotową komendą do ręcznego
wygenerowania raportu i kończy.

```python
    result = subprocess.run(
    [allure_cli, "generate", str(ALLURE_RESULTS_DIR), "-o", str(ALLURE_REPORT_DIR), "--clean"],
    capture_output=True, text=True, check=False,
)
```

Uruchamia `allure generate allure-results -o allure-report --clean`:

- `capture_output=True` – zbiera wyjście programu zamiast wyświetlać,
- `text=True` – wyjście jako tekst,
- `check=False` – nie zgłasza wyjątku przy błędzie, kod wyniku sprawdzasz sam.

```python
    if result.returncode == 0:
    terminalreporter.write_line("Allure report generated. Open it with: allure open ...", green=True)
else:
    terminalreporter.write_line(f"Allure report generation failed:\n{result.stdout}{result.stderr}", red=True)
```

Kod `0` oznacza sukces (zielony komunikat z komendą otwarcia raportu), każdy inny to błąd (czerwony, razem z wyjściem
programu).

```python
# endregion
```

Koniec regionu. To tylko znacznik dla IDE, który pozwala zwijać fragment kodu.

---

## 10. Kolejność zdarzeń podczas `pytest`

```
start sesji
 ├─ pytest_configure           → rejestracja PlainTestAllureReporter
 ├─ pytest_sessionstart        → usunięcie starego allure-report
 ├─ zbieranie testów
 │   └─ pytest_collection_modifyitems → known_bug => xfail
 │
 ├─ dla każdego testu:
 │   ├─ pytest_runtest_setup    → zapamiętaj pliki
 │   │    (fixture'y: auth_session [raz], logged_in_page [per test])
 │   ├─ test
 │   └─ pytest_runtest_teardown → dołącz nowe pliki do Allure
 │
 └─ pytest_terminal_summary    → environment.properties + allure generate
```

## 11. Na co uważać

- **Testy równoległe (`pytest-xdist`).** Mechanizm „pliki po minus pliki przed” zakłada, że w tym czasie powstają pliki
  tylko tego testu. Przy kilku procesach jednocześnie do raportu mogłyby trafić cudze załączniki. Tak samo każdy proces
  zalogowałby się osobno, bo fixture `session` jest na proces. Dopóki testy chodzą po kolei, to nie jest problem.
- **Ścieżki względne.** `allure-results` i `allure-report` liczą się od bieżącego katalogu, więc najlepiej uruchamiać
  `pytest` z głównego katalogu repo.
- **Komentarz w `ATTACHMENT_TYPES`.** Uwaga o śladzie (*trace*) stoi pod ostatnim wpisem, a dotyczy `.zip`.
  Przeniesienie jej nad tę linię uczyni kod czytelniejszym.
- **Wszystkie pliki `.zip` z katalogu `test-results` są dołączane.** Dziś tam leżą wyłącznie ślady Playwrighta, ale
  warto o tym pamiętać, gdybyś kiedyś zapisywał tam inne archiwa.