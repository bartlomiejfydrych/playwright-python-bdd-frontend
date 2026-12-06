# 🎭Playwright, testy i BDD – Notatki

# 📑Spis treści

- [START – rozpoczęcie pisania testów](#start--rozpoczęcie-pisania-testów)
    - [Struktura projektu – wstępna](#struktura-projektu--wstępna)
    - [pytest.ini – Czym jest](#pytestini--czym-jest)
    - [Base Page – src/pages/base_page.py](#base-page--srcpagesbase_pagepy)
    - [Home Page – src/pages/home_page.py](#home-page--srcpageshome_pagepy)
    - [Home Feature – tests/features/home.feature](#home-feature--testsfeatureshomefeature)
    - [Test Home – tests/steps/test_home.py](#test-home--testsstepstest_homepy)
    - [Uruchomienie testu](#uruchomienie-testu)
- [PROBLEM: Nietypowa ścieżka projektu](#problem-nietypowa-ścieżka-projektu)
- [PROBLEM: Brak logów kroków BDD w konsoli](#problem-brak-logów-kroków-bdd-w-konsoli)
- [PROBLEM: Brak SZCZEGÓŁOWYCH logów kroków BDD w konsoli](#problem-brak-szczegółowych-logów-kroków-bdd-w-konsoli)
- [PROBLEM: Nietypowa ścieżka projektu blokuje uruchamianie plików Python przez IDE](#problem-nietypowa-ścieżka-projektu-blokuje-uruchamianie-plików-python-przez-ide)
- [Base Page vs. Home Page – Czym się różnią](#base-page-vs-home-page--czym-się-różnią)
- [pytest-playwright-visual-snapshot – Konfiguracja porównywarki screenów](#pytest-playwright-visual-snapshot--konfiguracja-porównywarki-screenów)
- [Allure Report – Konfiguracja raportów z testów](#allure-report--konfiguracja-raportów-z-testów)

---

# 📄START – rozpoczęcie pisania testów

## Struktura projektu – wstępna

```
├───src
│   │   __init__.py
│   │   
│   └───pages
│           __init__.py
│           
├───tests
│   │   __init__.py
│   │   
│   ├───features
│   │       __init__.py
│   │       
│   └───steps
│           __init__.py
```

- `src` – Kod aplikacji testowej
    - `pages` – Pliki, które zawierają lokatory i metody danej pod-strony
- `tests` – Testy i scenariusze testowe
    - `features` – Miejsce na "historyjki" zapisane w **BDD**
    - `steps` – Testy łączące i realizujące założenia "historyjek"

## pytest.ini – Czym jest

To plik konfiguracyjny dla frameworka `pytest` — jeden z kilku możliwych formatów (alternatywy to `pyproject.toml`
z sekcją `[tool.pytest.ini_options]` albo `setup.cfg`). Pytest szuka go automatycznie w katalogu głównym projektu
i na jego podstawie ustawia swoje zachowanie, zanim jeszcze zacznie zbierać testy.

**Dlaczego go dodajemy:**

1. `pythonpath = .` — dodaje katalog główny repo do ścieżki importów Pythona. Dzięki temu
   `from src.pages.home_page import HomePage` działa bez błędu `ModuleNotFoundError`, mimo że nie instalujesz projektu
   jako pakietu (`pip install -e .`) ani nie kombinujesz z `sys.path.append(...)` w każdym pliku.
2. `bdd_features_base_dir = tests/features` — to ustawienie pluginu `pytest-bdd`. Mówi mu, gdzie domyślnie szukać plików
   `.feature`, żebyś w każdym pliku step-defów nie musiał podawać pełnej ścieżki względnej.
3. `base_url = ...` — to ustawienie pluginu `pytest-base-url` (używanego też przez `pytest-playwright`).
   Pozwala w kodzie robić `page.goto("/login")` zamiast wpisywać pełny adres za każdym razem — Playwright doklei
   `base_url` automatycznie.

Zawartość:

```ini
[pytest]
bdd_features_base_dir = tests/features
pythonpath = .
base_url = https://automationteststore.com/
```

## Base Page – src/pages/base_page.py

Klasa bazowa, po której dziedziczą wszystkie konkretne strony. Trzyma wspólne, powtarzalne akcje (nawigacja, pobranie
tytułu), żeby nie duplikować tego w każdej stronie.

```python
from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def goto(self, path: str = "/"):
        self.page.goto(path)

    def title(self) -> str:
        return self.page.title()
```

## Home Page – src/pages/home_page.py

Konkretna strona, dziedzicząca po `BasePage`. Docelowo tu będą lądować lokatory elementów i metody typu
`click_login_button()`, `fill_search(text)` itd.

```python
from src.pages.base_page import BasePage


class HomePage(BasePage):
    def open(self):
        self.goto("/")
```

## Home Feature – tests/features/home.feature

Plik Gherkin opisujący scenariusz w języku naturalnym (biznesowym). To "kontrakt" — nie zawiera Pythona, tylko kroki,
które później podłączysz do kodu.

```gherkin
Feature: Home page

  Scenario: User opens the home page
    Given the user opens the home page
    Then the page title should be "A place to practice your automation skills!"
```

Jeśli tytuł strony jest długi, to warto:

- Włączyć **DevTools**
- W zakładce `Elements` wcisnąć `Ctrl + F`
- W wyszukiwarce wpisać `title`
- Skopiować

## Test Home – tests/steps/test_home.py

Tu łączysz plik `.feature` z rzeczywistym kodem — każdemu krokowi Gherkina (`Given`/`Then`) odpowiada funkcja Pythona
z dekoratorem `pytest-bdd`.

```python
import pytest
from pytest_bdd import scenarios, given, then, parsers

from src.pages.home_page import HomePage

scenarios("../features/home.feature")


@pytest.fixture
def home_page(page):
    return HomePage(page)


@given("the user opens the home page")
def open_home_page(home_page):
    home_page.open()


@then(parsers.parse('the page title should be "{expected_title}"'))
def check_title(home_page, expected_title):
    assert home_page.title() == expected_title
```

`page` to fixture, którą dostajesz gratis z `pytest-playwright` — otwiera przeglądarkę i stronę przed każdym testem,
zamyka po.

## Uruchomienie testu

```bash
playwright install
pytest --headed
```

`playwright install` ściąga binarki przeglądarek (jednorazowo). `--headed` pokazuje przeglądarkę na żywo, żebyś od razu
zobaczył, czy scenariusz faktycznie się wykonuje.

---

# 📄PROBLEM: Nietypowa ścieżka projektu

## Błąd:

`ERROR: path cannot contain [] parametrization: D:\[1]-Projekty\playwright-python-bdd-frontend`

Świetny trop — to konkretny, znany mechanizm w pytestcie, a nie przypadkowy błąd.

## Skąd się bierze ten błąd

Kiedy uruchamiasz `pytest` **bez podania żadnej ścieżki** (i bez ustawienia `testpaths` w konfiguracji), pytest
domyślnie bierze jako argument katalog, z którego został wywołany — czyli w Twoim przypadku pełną ścieżkę
`D:\[1]-Projekty\playwright-python-bdd-frontend`.

Problem w tym, że pytest ma wbudowaną składnię do wybierania konkretnych, sparametryzowanych testów z linii poleceń,
np.:

```
pytest test_file.py::test_foo[param1]
```

Wszystko po znaku `[` jest interpretowane jako "selection part" (wybór konkretnego wariantu parametryzacji). Skoro Twój
katalog nazywa się `[1]-Projekty`, pytest widzi tam nawias kwadratowy i próbuje go sparsować jako część takiej składni —
i się wykłada, bo to oczywiście nie jest prawidłowy zapis.

To nie jest błąd w Twoim kodzie ani konfiguracji — to kolizja nazwy katalogu ze składnią pytesta.

## Jak to naprawić

**Opcja A (szybka, bez ruszania struktury folderów na dysku)** — powiedz pytestowi wprost, gdzie szukać testów, żeby nie
musiał zgadywać z katalogu wywołania. Dodaj do `pytest.ini`:

```ini
[pytest]
bdd_features_base_dir = tests/features
pythonpath = .
base_url = https://example.com
testpaths = tests
```

`testpaths = tests` sprawia, że gdy odpalisz gołe `pytest` (bez argumentów), użyje relatywnej ścieżki `tests` zamiast
pełnej ścieżki katalogu roboczego — a `tests` nie zawiera nawiasów, więc problem znika. To samo osiągniesz, jawnie
wołając `pytest tests`.

**Opcja B (bardziej fundamentalna)** — usuń `[1]` z nazwy katalogu na dysku (np. `Projekty` zamiast `[1]-Projekty`).
Nawiasy kwadratowe w ścieżkach potrafią sprawiać problemy nie tylko pytestowi, ale też innym narzędziom (część CLI,
niektóre biblioteki glob/regex), więc to rozwiązanie jest "czystsze" na dłuższą metę, ale wymaga przeniesienia repo i
ewentualnej aktualizacji np. skróconych ścieżek w IDE.

Polecam zacząć od **Opcji A** — jest nieinwazyjna i powinna od razu rozwiązać problem. Jeśli używasz np. PyCharm/VS Code
z konfiguracją uruchamiania testów, która sama wstawia pełną ścieżkę jako argument, sprawdź też tam ustawienia — może
być konieczne dodanie `tests` jako working directory / argumentu, zamiast pozwalać IDE użyć ścieżki bezwzględnej.

---

# 📄PROBLEM: Brak logów kroków BDD w konsoli

Tak, to normalne w domyślnej konfiguracji — pytest z pluginem `pytest-bdd` **nie loguje** poszczególnych kroków Gherkina
do konsoli "z automatu". Widzisz tylko standardowy output pytesta (nazwa testu + PASSED/FAILED), a nie np.:

```
Given the user opens the home page ... OK
Then the page title should be "Example Domain" ... OK
```

## Jak zobaczyć kroki w konsoli

`pytest-bdd` ma wbudowany reporter, który to pokazuje — trzeba go tylko włączyć:

```bash
pytest --gherkin-terminal-reporter -v
```

Możesz też dodać to na stałe do `pytest.ini`, żeby nie pisać flagi za każdym razem:

```ini
[pytest]
bdd_features_base_dir = tests/features
pythonpath = .
base_url = https://example.com
testpaths = tests
addopts = --gherkin-terminal-reporter -v
```

`addopts` dokleja te flagi do każdego uruchomienia `pytest`, więc dostaniesz czytelny log krok po kroku bez pamiętania o
dodatkowych opcjach.

## Po co w takim razie te adnotacje BDD, skoro i tak nie widać ich domyślnie?

Adnotacje (`@given`, `@when`, `@then` + plik `.feature`) nie służą przede wszystkim do logowania w konsoli — to efekt
uboczny, który i tak łatwo włączyć. Ich prawdziwy sens to:

1. **Żywa dokumentacja** — plik `.feature` opisuje zachowanie aplikacji w języku naturalnym (Gherkin), zrozumiałym dla
   osób nietechnicznych (PO, QA manualny, biznes). Kod Pythona jest schowany pod spodem.

2. **Rozdzielenie "co" od "jak"** — scenariusz mówi *co* ma się zdarzyć (`Given user is logged in`,
   `When user clicks checkout`), a implementacja w kroku decyduje *jak* to zrobić (klikanie w konkretny selektor,
   wywołanie Page Objectu itd.). Możesz zmieniać implementację, nie ruszając scenariusza.

3. **Reużywalność kroków** — raz zdefiniowany krok (`@given("the user is logged in")`) możesz wykorzystać w wielu
   różnych scenariuszach/feature'ach, bez kopiowania kodu.

4. **Czytelne raporty** (np. z Allure czy właśnie `--gherkin-terminal-reporter`) — pokazują wynik testu w kontekście
   kroków biznesowych, a nie tylko "test_login_flow PASSED".

5. **Współpraca przy specyfikacji** — w podejściu BDD scenariusze pisze się (albo współtworzy) jeszcze przed kodem, jako
   ustalenie "czego oczekujemy od funkcji" — stąd nazwa Behaviour-Driven Development.

Jeśli w Twoim zespole nikt nietechniczny nie czyta plików `.feature`, a raporty w stylu Gherkina nie są potrzebne, to
szczerze — sam framework testowy (bez BDD, samo `pytest` + Page Object) też by wystarczył. BDD ma sens głównie wtedy,
gdy faktycznie chcesz tego mostu między "specyfikacją po angielsku" a kodem. Warto to sobie na starcie przemyśleć, żeby
nie dokładać warstwy, z której nikt nie skorzysta.

---

# 📄PROBLEM: Brak SZCZEGÓŁOWYCH logów kroków BDD w konsoli

Dobre spostrzeżenie — to zależy od poziomu "verbosity" (`-v`).

`--gherkin-terminal-reporter` ma trzy tryby:

- brak `-v` → standardowy output pytesta (kropki/nazwy testów)
- **`-v`** (pojedyncze) → tylko `Feature:` + `Scenario: ... PASSED` (dokładnie to, co widzisz)
- **`-vv`** (podwójne) → dodatkowo wypisuje każdy krok (`Given`/`When`/`Then`) osobno

Czyli żeby zobaczyć poszczególne kroki, potrzebujesz `-vv`, nie `-v`. Zaktualizuj `pytest.ini`:

```ini
[pytest]
bdd_features_base_dir = tests/features
pythonpath = .
base_url = https://example.com
testpaths = tests
addopts = --gherkin-terminal-reporter -vv
```

Po tej zmianie powinieneś zobaczyć coś w stylu:

```
Feature: Home page
    Scenario: User opens the home page
        Given the user opens the home page
        Then the page title should be "A place to practice your automation skills!"
    PASSED
```

---

# 📄PROBLEM: Nietypowa ścieżka projektu blokuje uruchamianie plików Python przez IDE

> Problem: `[1]` w ścieżce projektu psuło pytest + venv

Kontekst: repozytorium leżało w `D:\[1]-Projekty\playwright-python-bdd-frontend`. Nawias kwadratowy w nazwie folderu
powodował dwa niezależne od siebie problemy — opisane niżej wraz z pełnym rozwiązaniem krok po kroku.

### 1. Błąd pytest: `path cannot contain [] parametrization`

**Objaw**

Uruchomienie testu w PyCharm przez kliknięcie prawym na plik step-defów → Run kończyło się błędem:

```
ERROR: path cannot contain [] parametrization: D:\[1]-Projekty\playwright-python-bdd-frontend\tests\steps\test_home.py
```

**Przyczyna**

Pytest, odbierając ścieżkę do zebrania testów, szuka w niej znaku `[`, bo w tej formie zapisuje się ID
sparametryzowanych testów (`test_foo.py::test_x[param]`). PyCharm, generując konfigurację Run dla kliknięcia prawym na
plik, wstawia tam **pełną, bezwzględną ścieżkę** do pliku testowego. Skoro ta ścieżka zawierała `[1]-Projekty`, pytest
próbował to zinterpretować jako selektor parametryzacji i się wykładał. To ograniczenie samego pytesta, niezwiązane z
pytest-bdd.

**Rozwiązanie, które wybraliśmy: zmiana nazwy katalogu**

1. Zamknij PyCharm i wszystkie okna terminala/cmd otwarte w tym katalogu (żeby Windows nie blokował plików podczas
   zmiany nazwy).
2. W Eksploratorze plików zmień nazwę `D:\[1]-Projekty` na np. `D:\Projekty`. Cały projekt, włącznie z folderem `.git`,
   przenosi się razem z folderem nadrzędnym — historia Gita zostaje nienaruszona.
3. Otwórz projekt w PyCharm ponownie, wskazując nową lokalizację: `File → Open` →
   `D:\Projekty\playwright-python-bdd-frontend`.

*(Rozważane, ale niewykorzystane alternatywy: junction/symlink katalogu bez nawiasów wskazujący na oryginalny folder,
albo ręczna edycja konfiguracji Run w PyCharm tak, żeby working directory + względna ścieżka do testu nie zawierały `[`.
Zmiana nazwy katalogu była prostsza, bo projekt był jeszcze na wczesnym etapie.)*

### 2. Błąd WindowsApps: „nie znaleziono Python"

**Objaw**

Po zmianie nazwy katalogu trzeba było odtworzyć venv (stare środowisko ma zaszyte bezwzględne ścieżki w skryptach
aktywacyjnych i nie da się go po prostu przenieść). Próba uruchomienia `python -m venv venv` kończyła się błędem:

```
nie znaleziono Python; uruchom bez argumentów, aby zainstalować
```

**Przyczyna**

`python` w zmiennej PATH wskazywał najpierw na atrapę — tzw. App Execution Alias — w
`C:\Users\<user>\AppData\Local\Microsoft\WindowsApps\python.exe`, zamiast na prawdziwy interpreter w
`C:\Users\<user>\AppData\Local\Python\bin\python.exe`. Ta atrapa, uruchomiona bez argumentów, miałaby otworzyć Microsoft
Store, ale z argumentem (`-m venv`) tylko zwraca błąd.

**Rozwiązanie krok po kroku**

1. Sprawdź, co widzi terminal:
   ```
   where python
   ```
   Jeśli pierwszy wpis to ścieżka z `WindowsApps\python.exe` — to on wygrywa pierwszeństwo w PATH i jest źródłem
   problemu.

2. Wyłącz alias w Ustawieniach Windows: `Ustawienia` → `Aplikacje` → `Zaawansowane ustawienia aplikacji` →
   `Aliasy wykonywania aplikacji`. Znajdź wpisy `python.exe` / `python3.exe` i przełącz na **Wyłączone**. To samo w
   sobie może nie wystarczyć, stąd krok 3.

3. Usuń fizycznie pliki-atrapy:
   ```
   cd C:\Users\<user>\AppData\Local\Microsoft\WindowsApps
   del python.exe
   del python3.exe
   ```
   Przy błędzie dostępu — uruchom to samo okno cmd jako administrator.

4. Zweryfikuj:
   ```
   where python
   python --version
   ```
   Powinien zostać już tylko jeden wpis, a `--version` ma zwrócić poprawny numer (u nas 3.14.5).

5. Otwórz nowe okno terminala przed kolejną próbą — PATH bywa odczytywany raz, przy starcie sesji.

**Utworzenie środowiska — ostatecznie przez PyCharm**

Zamiast ręcznego `python -m venv venv`, środowisko założyliśmy przez okno **Add Python Interpreter**:

1. `Settings` → `Project` → `Python Interpreter` → `Add Interpreter` → `Add Local Interpreter`.
2. `Environment: Generate new`, `Type: Virtualenv`.
3. `Base Python`: wskaż `...\Local\Python\bin\python.exe` (3.14), jeśli nie zaznaczony automatycznie.
4. `Location`: domyślne `...\.venv` jest w porządku (folder ukryty) — albo zmień na `...\venv` dla spójności ze starą
   nazwą.
5. Zostaw odznaczone `Inherit packages from base interpreter` i `Make available to all projects`.
6. `OK` — PyCharm tworzy środowisko i ustawia je jako interpreter projektu.

*(Jeśli wcześniej próbowałeś też `python -m venv venv` z linii poleceń przed naprawieniem WindowsApps, mógł powstać
pusty/niekompletny folder `venv` obok nowego `.venv` — taki folder po prostu skasuj.)*

### 3. Instalacja zależności — `requirements.txt`

1. Utwórz w katalogu głównym `requirements.txt`:
   ```
   playwright==1.63.0
   pytest-bdd==8.1.0
   pytest-playwright==0.9.0
   pytest==9.1.1
   python-slugify
   requests
   ```
2. Zainstaluj jedną komendą: `pip install -r requirements.txt`
3. Doinstaluj binaria przeglądarek osobno (to nie jest paczka pip): `playwright install`
4. Żeby plik był aktualny po kolejnych instalacjach: `pip freeze > requirements.txt`
5. Dopisz `requirements.txt` do Gita, a `.venv/` dodaj do `.gitignore`.

### 4. `pytest.ini` — `testpaths = tests`

Linia została w konfiguracji, mimo że pierwotny powód (obejście nawiasu w ścieżce) zniknął wraz ze zmianą nazwy
katalogu — nadal ogranicza domyślne przeszukiwanie testów (gołe `pytest`) do katalogu `tests` zamiast całego katalogu
roboczego, co zapobiega zaglądaniu np. do `.venv`:

```ini
testpaths = tests
```

---

# 📄Base Page vs. Home Page – Czym się różnią

`BasePage` **nie wskazuje na żadną konkretną stronę**. To klasa bazowa ze wspólnymi mechanizmami, z których korzystają
wszystkie Page Objecty. `HomePage` opisuje jedną konkretną stronę.

|                                  | `BasePage`                                | `HomePage`                                              |
|----------------------------------|-------------------------------------------|---------------------------------------------------------|
| **Rola**                         | wspólny fundament dla wszystkich stron    | model strony głównej                                    |
| **Wie o**                        | obiekcie `Page` z Playwrighta             | `#featured`, `a.logo`, kafelkach produktów, kategoriach |
| **Lokatory**                     | brak                                      | wszystkie, ale tylko dla tej strony                     |
| **Metody**                       | `goto()`, `title()`                       | `search()`, `add_product_to_cart()`, `open_category()`  |
| **Liczba instancji w projekcie** | jedna klasa, dziedziczona przez wszystkie | jedna na każdą stronę (`LoginPage`, `CartPage`...)      |

Kod tylko wygląda, jakby dotyczył tego samego, bo `HomePage` **dziedziczy** po `BasePage` (`class HomePage(BasePage)`) i
dostaje jej metody. `home.goto("/")` i `home.title()` działają w `HomePage` bez ponownego pisania, bo pochodzą z
`BasePage`.

**Po co ten podział**

Elementy, które powtarzają się na każdej podstronie, piszesz raz w `BasePage`. Wtedy `HomePage`, `LoginPage` czy
`CartPage` dostają je za darmo. Dobre kandydatki do przeniesienia do `BasePage`:

- nagłówek: logo, menu górne, wyszukiwarka, mini-koszyk, przełącznik waluty (są na każdej podstronie),
- stopka z linkami, newsletter, "Back to top",
- wspólne akcje: `click_cart()`, `search()`, `change_currency()`,
- pomocnicze: `wait_for_url()`, `scroll_to_footer()`.

Teraz mam je w `HomePage`, więc przy dodaniu `LoginPage` trzeba by je skopiować. Lepiej je tam przenieść, a w `HomePage`
zostawić tylko to, co jest unikalne dla strony głównej: sekcje produktowe, baner, promo, karuzelę marek, testimoniale.

---

# 📄pytest-playwright-visual-snapshot – Konfiguracja porównywarki screenów

Notatki z konfiguracji testów wizualnych w projekcie `playwright-python-bdd-frontend`
(Python + Playwright + pytest + pytest-bdd).

## 1. Po co to wszystko

Dotychczasowe testy sprawdzały głównie **funkcjonalność** Frontendu (kliknięcia, teksty, przepływy).
Brakowało sprawdzania **wyglądu** strony.

- Asercje na właściwości CSS całej strony nie mają sensu: jest ich mnóstwo, są kruche i nie mówią, jak strona
  naprawdę wygląda.
- Lepszy sposób to **porównywanie zrzutów ekranu** (visual regression): test robi screenshot elementu lub strony
  i porównuje go piksel po pikselu z zapisanym wcześniej **wzorcem** (baseline). Różnica ➤ test się wywala
  i pokazuje obraz z zaznaczonymi zmianami.

### Dlaczego wtyczka, a nie wbudowane narzędzie

- W Playwright dla **Node/TypeScript** jest wbudowane `expect(page).toHaveScreenshot()`.
- W Playwright dla **Pythona nie ma** odpowiednika. Są tylko `page.screenshot()` i `locator.screenshot()`,
  a porównanie trzeba zrobić samemu albo użyć gotowej biblioteki.
- Wybrane rozwiązanie: **`pytest-playwright-visual-snapshot`**. Daje fixture `assert_snapshot`, zapisuje wzorce,
  porównuje i generuje obrazy z różnicami.
  Alternatywy, których nie wybraliśmy: własny helper na Pillow, usługi zewnętrzne (Percy, Applitools, Argos, Lost
  Pixel).

### Co to jest „wtyczka" w tym przypadku

To zwykła paczka z PyPI i instaluje się jak każda zależność (`pip install` + wpis w `requirements.txt`).
Nazywa się **pluginem pytesta**, bo rejestruje się w pytescie sama (entry points). Po instalacji fixture
`assert_snapshot` i opcja `--update-snapshots` są dostępne bez żadnego `import` ani wpisu w `conftest.py`.
Tak samo działają `pytest-playwright` i `pytest-bdd`.

## 2. Instalacja

Wymagania: Python **3.11+**. Sprawdzone z: pytest 9.1.1, Playwright 1.63, pytest-playwright 0.9.0, pytest-bdd 8.1.0.

1. Aktywuj venv projektu (Windows):
   ```
   .venv\Scripts\activate
   ```
2. Zainstaluj paczkę:
   ```
   pip install pytest-playwright-visual-snapshot==0.5.1
   ```
   Wciągnie też: `pillow`, `pixelmatch`, `structlog-config`.
3. Sprawdź, czy pytest ją wykrył:
   ```
   pytest --help | findstr snapshot
   ```
   Powinna być widoczna opcja `--update-snapshots` i ustawienia `playwright_visual_snapshot_*`.
4. Dopisz **ręcznie** jedną linię do `requirements.txt`:
   ```
   pytest-playwright-visual-snapshot==0.5.1
   ```
   Ręcznie, bo `pip freeze > requirements.txt` potrafi przepisać cały plik w innym formacie.
   Po zmianie sprawdź `git diff`, czy zmieniła się tylko ta jedna linia.

## 3. Konfiguracja (4 punkty)

Wtyczka działa na ustawieniach domyślnych, ale te 4 rzeczy warto ustawić **przed** wygenerowaniem
pierwszych wzorców, bo późniejsza zmiana oznacza ich ponowne generowanie lub porządki.

### 3.1. Stały viewport – `tests/conftest.py`

```python
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Fixed window size, so that screenshots always have the same dimensions
    return {**browser_context_args, "viewport": {"width": 1920, "height": 1080}}
```

**Po co:** bez stałego viewportu rozmiar zrzutu zależy od okna przeglądarki. Gdy rozmiar się zmieni,
porównanie kończy się błędem różnicy wymiarów zamiast czytelnego diffu.

**Jak działa:** `browser_context_args` to fixture z `pytest-playwright` zbierające opcje kontekstu przeglądarki.
Nasza wersja o tej samej nazwie je nadpisuje, ale przez `**browser_context_args` zachowuje wcześniejsze
ustawienia (np. `base_url`) i tylko dokłada `viewport`. Fixture `new_context` (używany w `logged_in_page`)
też z niego korzysta, więc zalogowane strony dostają ten sam viewport automatycznie.

**Rozmiar:** 1920×1080 to najczęstsza rozdzielczość pulpitu. Domyślny viewport Playwrighta to 1280×720.
Ważniejsze od wartości jest to, żeby była **stała**. Jej zmiana później = ponowne generowanie wszystkich wzorców. (Jeśli
wybrałeś inny rozmiar, popraw go tutaj.)

### 3.2. Ścieżki wzorców – `pytest.ini`

W sekcji `SYSTEM CONFIGURATION`, po linii `pythonpath = .`:

```ini
# Ustawienia pluginu `pytest-playwright-visual-snapshot`. Wzorce (baseline) trzymamy obok testów i commitujemy do repo.
playwright_visual_snapshots_path = tests/snapshots
# Obrazy z nieudanych porównań (actual, expected, diff). Ten katalog jest w .gitignore i czyści się przy każdym uruchomieniu.
playwright_visual_snapshot_failures_path = snapshot_failures
```

**Po co:** wzorce lądują w `tests/snapshots/<plik_testu>/<nazwa_testu>/`, a nie w domyślnym `__snapshots__`
w katalogu głównym. Katalog z błędami ma jawną nazwę zgodną z `.gitignore`.

**Uwagi:**

- Ścieżki liczone są od katalogu głównego repo (tam, gdzie `pytest.ini`), więc pytest uruchamiamy stamtąd.
- Wtyczka **czyści** `snapshot_failures` na początku każdego uruchomienia, więc nie trzymamy tam nic cennego.
- Katalogów `tests/snapshots` i `snapshot_failures` **nie tworzymy ręcznie**. Wtyczka zrobi to sama,
  a Git i tak nie śledzi pustych katalogów.

### 3.3. `.gitignore`

W sekcji `MY FILES`, pod `temp`:

```
temp
snapshot_failures
```

**Po co:** obrazy z nieudanych porównań (`actual_`, `expected_`, `diff_`) powstają przy każdym uruchomieniu
i nie mają trafiać do repo.

**Wzorce (`tests/snapshots/`) commitujemy.** Sprawdzone: `.gitignore` nie ma wzorców typu `*.png`
ani `snapshots`, więc te pliki nie będą ignorowane.

### 3.4. Marker `visual` – `pytest.ini`

W sekcji `markers =`, na końcu listy (wcięcie 4 spacje):

```ini
    cart
    visual
```

**Po co:** bez rejestracji pytest ostrzega o nieznanym markerze (`PytestUnknownMarkWarning`) przy każdym
scenariuszu z tagiem `@visual`. Marker pozwala też uruchamiać testy wizualne osobno:

```
pytest -m visual
pytest -m "not visual"
```

### Szybka kontrola po konfiguracji

```
pytest --collect-only -q
```

Nie powinno być żadnych błędów konfiguracji.

## 4. Jak to działa w użyciu (do zapamiętania)

Podstawowe użycie w teście:

```python
def test_cos(page, assert_snapshot):
    page.goto("/")
    assert_snapshot(page)  # cała strona
    assert_snapshot(locator)  # pojedynczy element
```

W testach BDD wywołanie ląduje w kroku (`@then`), a `assert_snapshot` jest dostępny jako fixture.

| Sytuacja                        | Co się dzieje                                                                                                                 |
|---------------------------------|-------------------------------------------------------------------------------------------------------------------------------|
| **Pierwsze uruchomienie** testu | Zapisuje wzorzec i test **specjalnie się wywala** („New snapshot(s) created"). Obejrzyj obraz, zacommituj i uruchom ponownie. |
| **Kolejne uruchomienia**        | Porównuje z wzorcem. Przy różnicy w `snapshot_failures/` pojawiają się `actual_`, `expected_` i `diff_`.                      |
| **Świadoma zmiana wyglądu**     | `pytest -m visual --update-snapshots`, potem przegląd obrazów i commit.                                                       |

### Dobre praktyki i pułapki

- **Wzorce są osobne dla każdego systemu** (w nazwie pliku jest `win32` lub `linux`). Wzorce z Windowsa
  nie zadziałają na Linuxie, np. w CI. Tam trzeba wygenerować własne (fonty i antyaliasing się różnią).
- **`threshold` (domyślnie 0.1)** to czułość porównania koloru pojedynczego piksela, a **nie** dopuszczalny
  procent różnic. Można go podać na wywołanie: `assert_snapshot(..., threshold=0.2)`.
- **Strona jest zewnętrzna** (automationteststore.com) i może mieć zmienną treść (baner, karuzela, polecane
  produkty). Dlatego:
    - porównujemy raczej **komponenty** (`locator`) niż całe strony,
    - zmienne fragmenty **maskujemy**: `assert_snapshot(el, mask_elements=["#selektor"])`
      albo globalnie w `pytest.ini` przez `playwright_visual_snapshot_masks`.
- Przed zrzutem warto poczekać, aż obrazy się załadują (np. `page.wait_for_load_state("networkidle")`).
- Wtyczka wyłącza animacje na czas zrzutu (`animations="disabled"`).
- Opcje, które mogą się przydać: `--ignore-size-diff` (diff nawet przy zmianie wymiarów obrazu),
  `--disable-visual-snapshots` (pominięcie asercji wizualnych).

## 5. Podsumowanie zmian w repo

| Plik                | Zmiana                                                                                                       |
|---------------------|--------------------------------------------------------------------------------------------------------------|
| `requirements.txt`  | `pytest-playwright-visual-snapshot==0.5.1`                                                                   |
| `tests/conftest.py` | fixture `browser_context_args` ze stałym viewportem                                                          |
| `pytest.ini`        | 2 ścieżki (`playwright_visual_snapshots_path`, `playwright_visual_snapshot_failures_path`) + marker `visual` |
| `.gitignore`        | `snapshot_failures`                                                                                          |

## 6. Co dalej

- Napisać pierwsze testy wizualne (feature + kroki z `assert_snapshot`) i wygenerować wzorce.
- Zdecydować, które komponenty i strony porównywać oraz co maskować.
- Jeśli pojawi się CI na Linuxie: wygenerować tam osobne wzorce, najlepiej w tym samym środowisku (np. Docker).

---

# 📄Allure Report – Konfiguracja raportów z testów

Notatki z konfiguracji raportów z testów w projekcie `playwright-python-bdd-frontend`
(Python + Playwright + pytest + pytest-bdd).

Opis jest pisany krok po kroku, tak żeby osoba, która nie widziała projektu, mogła skonfigurować wszystko od zera.
Krótki opis samych pakietów jest w osobnym pliku:
[Dependencies — Opis](../../project-configuration/README.md#dependencies--opis).

Sprawdzone z: Allure CLI 2.46.2, Java (Amazon Corretto) 21.0.11, `allure-pytest-bdd` 2.16.2, pytest 9.1.1,
pytest-bdd 8.1.0, pytest-playwright 0.9.0, Windows + PyCharm.

## 1. Po co to wszystko

Po uruchomieniu testów konsola mówi tylko, ile testów przeszło, a ile nie. **Raport** pokazuje więcej:

- każdy scenariusz z jego krokami `Given / When / Then`,
- przy testach, które się nie powiodły: błąd, **screenshot**, **nagranie wideo** i **trace**,
- przy testach wizualnych: obrazy `actual`, `expected` i `diff` (czyli co dokładnie się zmieniło na stronie),
- statystyki, podział na funkcjonalności i tagi (markery).

### Dlaczego nie ma tego „z pudełka"

- W Playwright dla **Node/TypeScript** są wbudowane reportery (`html`, `junit`, `json`).
- W Playwright dla **Pythona ich nie ma**. Testy uruchamia `pytest`, więc raport musi pochodzić z **pluginu do pytesta**.
- Playwright w Pythonie daje tylko **artefakty** do diagnozy (zrzuty ekranu, wideo, trace). Raport trzeba zbudować samemu.

### Możliwości, które rozważaliśmy

| Rozwiązanie                         | Zalety                                                       | Wady                                                              |
|-------------------------------------|--------------------------------------------------------------|-------------------------------------------------------------------|
| `pytest-html`                       | czysty pakiet z `pip`, jeden plik HTML, bez Javy             | słabo pokazuje kroki Gherkina i załączniki                        |
| **Allure** (`allure-pytest-bdd`)    | kroki BDD, załączniki, tagi, ładny raport                    | raport generuje osobny program (**Allure CLI**, wymaga **Javy**)  |
| Allure 3 (Node.js)                  | bez Javy                                                     | w momencie pisania notatek (grudzień 2026) opisywane jako beta    |

**Wybrane rozwiązanie: Allure 2** (`allure-pytest-bdd` + Allure CLI + Java).

### Z czego składa się Allure (to ważne)

Allure to **dwie osobne części**. Najczęstszy błąd to myślenie, że wystarczy `pip install`.

```text
1) allure-pytest-bdd  (pakiet Pythona, pip)
      ↓
   w trakcie testów zapisuje surowe wyniki (JSON + załączniki) do katalogu allure-results/

2) Allure CLI  (osobny program, wymaga Javy, NIE jest z pip)
      ↓
   zamienia allure-results/ na gotowy raport HTML
```

Bez części 2 testy nadal się wykonują i `allure-results` się zapisuje, ale raportu HTML nie da się wygenerować.

## 2. Wymagania: Java (sprawdzenie i instalacja)

**Dlaczego Java:** Allure CLI w wersji 2 jest napisane w Javie. Potrzebna jest **Java 8 lub nowsza** (JRE albo JDK).
Java jest potrzebna **tylko** do generowania i otwierania raportu. Same testy jej nie używają.

### 2.1. Sprawdzenie, czy Java jest zainstalowana

Otwórz terminal (CMD) i wpisz:

```
java -version
```

**Jeżeli jest zainstalowana**, zobaczysz coś takiego (wersja `8` lub wyższa jest w porządku):

```
openjdk version "21.0.11" 2026-04-21 LTS
OpenJDK Runtime Environment Corretto-21.0.11.10.1 (build 21.0.11+10-LTS)
OpenJDK 64-Bit Server VM Corretto-21.0.11.10.1 (build 21.0.11+10-LTS, mixed mode, sharing)
```

Wtedy **przejdź do punktu 3**.

**Jeżeli nie jest zainstalowana**, zobaczysz:

```
'java' is not recognized as an internal or external command,
operable program or batch file.
```

Wtedy wykonaj punkt 2.2.

### 2.2. Instalacja Javy

1. Wejdź na stronę dystrybucji Javy, np. **Temurin**: https://adoptium.net/ (alternatywa: **Amazon Corretto**)
2. Pobierz instalator dla Windows (najlepiej wersję **LTS**, czyli z długim wsparciem)
3. Uruchom instalator. Jeżeli ma opcje dodania Javy do `PATH` oraz ustawienia `JAVA_HOME`, zaznacz je
4. **Zamknij i otwórz ponownie terminal** (i IDE). Stare okna nie widzą zmian w `PATH`
5. Sprawdź ponownie `java -version`. Powinien pojawić się numer wersji

> Jeżeli nie chcesz instalować Javy: patrz punkt 12 (Allure 3 oparte o Node.js albo `pytest-html`).

## 3. Instalacja pakietów Pythona

1. Aktywuj venv projektu (Windows):
   ```
   .venv\Scripts\activate
   ```
2. Zainstaluj plugin:
   ```
   pip install allure-pytest-bdd==2.16.2
   ```
   Wciągnie też: `allure-python-commons` (wspólny kod Allure) i `attrs`.
3. Sprawdź, co się zainstalowało:
   ```
   pip list | findstr allure
   ```
   Powinny być widoczne `allure-pytest-bdd` i `allure-python-commons`.
4. Sprawdź, czy pytest wykrył plugin:
   ```
   pytest --help | findstr alluredir
   ```
   Powinny być widoczne opcje `--alluredir` i `--clean-alluredir`.
5. Dopisz **ręcznie** trzy linie do `requirements.txt` (plik jest alfabetyczny, więc idą na samą górę, a `attrs` przed `certifi`):
   ```
   allure-pytest-bdd==2.16.2
   allure-python-commons==2.16.2
   attrs==26.1.0
   ```
   Ręcznie, bo `pip freeze > requirements.txt` potrafi przepisać cały plik w innym formacie.
   Po zmianie sprawdź `git diff`, czy dodały się tylko te linie.
   Ktoś inny (lub CI) zainstaluje wszystko jedną komendą: `pip install -r requirements.txt`.

### Uwaga: NIE instaluj `allure-pytest`

Istnieje też pakiet `allure-pytest` (dla zwykłych testów pytest, bez BDD). To **konkurencyjny** plugin: `allure-pytest`
i `allure-pytest-bdd` rejestrują tę samą opcję `--alluredir`. Zainstalowane razem powodują błąd
`ValueError: option names {'--alluredir'} already added` (patrz punkt 10.1).

Do `pytest-bdd` wystarczy **samo `allure-pytest-bdd`**.

## 4. Instalacja Allure CLI

Allure CLI **nie instaluje się przez `pip`** i **nie trafia do `requirements.txt`**. To narzędzie środowiska
(podobnie jak polecenie `playwright install`).

1. Wejdź na stronę wydań Allure 2: https://github.com/allure-framework/allure2/releases
2. Pobierz najnowszy plik `allure-<wersja>.zip`
3. Rozpakuj go w stałe miejsce, np. `C:\Tools\allure`  
   W środku powinien być katalog `bin` z plikiem `allure.bat`
4. Dodaj katalog `bin` do zmiennej `Path` użytkownika:
   - `Start` → wpisz `Edytuj zmienne środowiskowe systemu` → `Zmienne środowiskowe`
   - W zmiennych użytkownika zaznacz `Path` → `Edytuj` → `Nowy`
   - Wklej ścieżkę do katalogu `bin`, np. `C:\Tools\allure\bin`
   - Zatwierdź wszystko przez `OK`
5. **Zamknij i otwórz ponownie** terminal oraz IDE (PyCharm). To krok, o którym najłatwiej zapomnieć
6. Sprawdź instalację (z aktywnym `.venv`):
   ```
   allure --version
   ```
   Powinien pojawić się numer wersji, np. `2.46.2`

### Alternatywa: Scoop

Można też użyć `scoop install allure`, ale wymaga to wcześniej zainstalowanego menedżera **Scoop**
(instaluje się go z PowerShella). Bez niego dostaniesz błąd:

```
'scoop' is not recognized as an internal or external command
```

Dla jednego narzędzia ręczna instalacja jest prostsza.

## 5. Wtyczka IDE „Allure" (otwieranie raportu z poziomu PyCharm)

Raport można otworzyć w przeglądarce z IDE, bez wpisywania poleceń:

1. Uruchom testy (`pytest`), żeby powstał katalog `allure-results`
2. Kliknij **prawym** przyciskiem na katalog `allure-results`
3. Wybierz `Allure` → `Serve`
4. Raport otworzy się w przeglądarce

Wtyczka działa tak jak polecenie `allure serve allure-results` (raport jest budowany na bieżąco z aktualnych wyników).
Opis instalacji wtyczki jest w: [Pluginy do IDE → Allure Report](../../project-configuration/README.md#allure-report).

Można więc korzystać z dwóch sposobów (patrz punkt 7):

| Sposób                                          | Co robi                                                                  |
|-------------------------------------------------|--------------------------------------------------------------------------|
| wtyczka IDE (`allure-results` → Allure → Serve) | otwiera raport zbudowany z ostatnich wyników                             |
| `allure open allure-report`                     | otwiera raport wygenerowany automatycznie przez `conftest.py` po testach |

## 6. Konfiguracja w repo

### 6.1. `pytest.ini` – `addopts`

Zamień linię `addopts` na:

```ini
addopts = --gherkin-terminal-reporter -vv
    --alluredir=allure-results --clean-alluredir
    --tracing retain-on-failure --video retain-on-failure --screenshot only-on-failure
```

| Opcja                          | Działanie                                                                                     |
|--------------------------------|-----------------------------------------------------------------------------------------------|
| `--alluredir=allure-results`   | katalog, do którego plugin zapisuje wyniki                                                    |
| `--clean-alluredir`            | czyści ten katalog przy każdym uruchomieniu, więc stare i nowe wyniki się nie mieszają        |
| `--tracing retain-on-failure`  | `trace.zip` tylko dla testów, które się nie powiodły                                          |
| `--video retain-on-failure`    | nagranie `.webm` tylko dla testów, które się nie powiodły                                     |
| `--screenshot only-on-failure` | zrzut ekranu `.png` tylko dla testów, które się nie powiodły                                  |

**Uwaga:** kolejne linie `addopts` muszą być **wcięte** (4 spacje). Bez wcięcia `pytest` ich nie dołączy do opcji.

`retain-on-failure` / `only-on-failure` oznaczają, że dla testów **zaliczonych** nic nie jest zapisywane. Dzięki temu
uruchomienia nie są wolniejsze ani cięższe niż to konieczne.

### 6.2. `.gitignore`

W sekcji `MY FILES`, pod `temp` i `snapshot_failures`:

```
allure-results
allure-report
test-results
```

**Po co:** to wyniki i raporty generowane przy każdym uruchomieniu, nie mają trafiać do repo.
`test-results` to katalog, w którym `pytest-playwright` zapisuje screenshoty, wideo i trace.

### 6.3. `tests/conftest.py`

Sam plugin zapisuje kroki i błędy, ale **nie wie**, że Playwright zapisał screenshot, wideo czy trace, ani że test
wizualny zostawił obrazy w `snapshot_failures`. Dlatego dopisujemy w `conftest.py` hooki, które dołączają te pliki
do raportu, czyszczą stary raport i generują nowy.

**Krok A.** Na samej górze pliku zamień importy na:

```python
import platform
import shutil
import subprocess
from pathlib import Path

import allure
import pytest
from allure_commons.types import AttachmentType
from playwright.sync_api import Page, Playwright, StorageState

from src.api.auth import login_via_api
```

**Krok B.** Na samym końcu pliku dopisz sekcję:

```python
# ==========================================================================================================
# region ALLURE REPORT
# ==========================================================================================================

# NOTE FOR ME: Ta nazwa musi się zgadzać z `--alluredir` w pytest.ini.
ALLURE_RESULTS_DIR = Path("allure-results")
ALLURE_REPORT_DIR = Path("allure-report")

# Extensions of the artifacts (from pytest-playwright and from the visual snapshots) attached to the report.
ATTACHMENT_TYPES = {
    ".png": AttachmentType.PNG,
    ".webm": AttachmentType.WEBM,
    ".zip": AttachmentType.ZIP,  # Playwright trace; open it with `playwright show-trace <file>` or https://trace.playwright.dev
}

_FILES_BEFORE_TEST = pytest.StashKey[set[Path]]()


def _artifact_dirs(config: pytest.Config) -> list[Path]:
    # `--output` is the pytest-playwright folder (screenshots, videos, traces).
    # The second one is the folder with the actual/expected/diff images of the visual tests.
    return [
        Path(config.getoption("--output")),
        Path(config.getini("playwright_visual_snapshot_failures_path")),
    ]


def _list_files(directories: list[Path]) -> set[Path]:
    return {path for directory in directories if directory.exists() for path in directory.rglob("*") if path.is_file()}


def pytest_sessionstart(session: pytest.Session) -> None:
    # Every run starts with a clean report, so an old report can never be mistaken for the new one.
    # NOTE FOR ME: `allure-results` czyści sam Allure (`--clean-alluredir` w pytest.ini), więc tu zostaje tylko gotowy raport.
    if not session.config.option.collectonly:
        shutil.rmtree(ALLURE_REPORT_DIR, ignore_errors=True)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_setup(item: pytest.Item):
    # Remember which files exist before the test, so that after it we can attach only the new ones.
    item.stash[_FILES_BEFORE_TEST] = _list_files(_artifact_dirs(item.config))
    yield


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item: pytest.Item):
    yield
    # NOTE FOR ME: Dopiero po teardownie pliki istnieją, bo Playwright zapisuje trace/wideo/screenshot przy zamykaniu
    # kontekstu. Allure zamyka wynik testu jeszcze później, więc załączniki można tu bezpiecznie dodać.
    # Dla testów, które przeszły, nic się nie pojawia (`retain-on-failure` / `only-on-failure`).
    before = item.stash.get(_FILES_BEFORE_TEST, set())
    for path in sorted(_list_files(_artifact_dirs(item.config)) - before):
        if path.suffix in ATTACHMENT_TYPES:
            allure.attach.file(
                str(path),
                name=path.name,
                attachment_type=ATTACHMENT_TYPES[path.suffix],
                extension=path.suffix.lstrip("."),
            )


def pytest_terminal_summary(terminalreporter, config: pytest.Config) -> None:
    # NOTE FOR ME: Robimy to tutaj, a nie w `pytest_sessionfinish`, bo w `sessionfinish` pytest jeszcze przechwytuje
    # wyjście (print i podproces nic by nie wypisały). Tu możemy pisać przez `terminalreporter`.
    if config.option.collectonly or not ALLURE_RESULTS_DIR.exists():
        return

    ALLURE_RESULTS_DIR.joinpath("environment.properties").write_text(
        "\n".join([
            f"Base_URL={config.getini('base_url')}",
            f"Browser={', '.join(config.getoption('--browser') or ['chromium'])}",
            f"Python={platform.python_version()}",
            f"OS={platform.platform()}",
        ]) + "\n",
        encoding="utf-8",
    )

    # Generates the HTML report automatically, when the Allure CLI is installed.
    allure_cli = shutil.which("allure")
    if allure_cli is None:
        terminalreporter.write_line(
            f"Allure CLI not found - report not generated. After installing it run: "
            f"allure generate {ALLURE_RESULTS_DIR} -o {ALLURE_REPORT_DIR} --clean",
            yellow=True,
        )
        return
    result = subprocess.run(
        [allure_cli, "generate", str(ALLURE_RESULTS_DIR), "-o", str(ALLURE_REPORT_DIR), "--clean"],
        capture_output=True, text=True, check=False,
    )
    if result.returncode == 0:
        terminalreporter.write_line(f"Allure report generated. Open it with: allure open {ALLURE_REPORT_DIR}", green=True)
    else:
        terminalreporter.write_line(f"Allure report generation failed:\n{result.stdout}{result.stderr}", red=True)


# endregion
# ==========================================================================================================
```

#### Jak to działa (po kolei)

| Fragment                         | Co robi i dlaczego                                                                                                  |
|----------------------------------|---------------------------------------------------------------------------------------------------------------------|
| `ATTACHMENT_TYPES`               | mówi, jakie pliki dołączamy: `.png` (zrzuty i obrazy wizualne), `.webm` (wideo), `.zip` (trace)                     |
| `_artifact_dirs()`               | wskazuje katalogi, w których pojawiają się artefakty: `--output` (`test-results`) i `snapshot_failures`             |
| `pytest_sessionstart`            | na starcie każdego uruchomienia usuwa stary `allure-report`, żeby nie pomylić go z nowym                            |
| `pytest_runtest_setup`           | **przed** testem zapamiętuje, jakie pliki już istnieją                                                              |
| `pytest_runtest_teardown`        | **po** teście dołącza do raportu tylko **nowe** pliki (różnica przed/po)                                            |
| `pytest_terminal_summary`        | zapisuje `environment.properties` i, jeżeli Allure CLI jest w `PATH`, generuje `allure-report`                      |

**Dlaczego załączniki dodajemy dopiero po teardownie:** Playwright zapisuje trace, wideo i screenshot dopiero przy
zamykaniu kontekstu przeglądarki, czyli przy sprzątaniu po teście. Wcześniej tych plików jeszcze nie ma.
Allure zamyka wynik testu jeszcze później, więc załączniki można w tym miejscu bezpiecznie dodać.

**Dlaczego raport generujemy w `pytest_terminal_summary`, a nie w `pytest_sessionfinish`:** w `sessionfinish` pytest
jeszcze przechwytuje wyjście, więc komunikaty z `print` i z podprocesu nigdzie by się nie wyświetliły. W
`pytest_terminal_summary` można pisać przez `terminalreporter`.

**Co jeśli nie ma Allure CLI:** testy działają normalnie, a na końcu pojawia się żółta podpowiedź z poleceniem do
ręcznego wygenerowania raportu. Konfiguracja nie psuje się bez Allure CLI.

## 7. Pierwsze uruchomienie i sprawdzenie

1. W terminalu z aktywnym `.venv`, w katalogu projektu:
   ```
   pytest
   ```
2. Na samym końcu wyniku, pod podsumowaniem, szukaj jednej z linii:
   - zielona: `Allure report generated. Open it with: allure open allure-report`
   - żółta: `Allure CLI not found - report not generated. ...` (brak Allure CLI w `PATH`, patrz punkt 4)
   - czerwona: `Allure report generation failed: ...` (wklej komunikat do wyszukiwarki lub przeanalizuj, patrz punkt 10)
3. Otwórz raport jednym z dwóch sposobów:
   - `allure open allure-report` (zatrzymanie: `Ctrl+C`)
   - albo prawy klik na `allure-results` → `Allure` → `Serve`

### Co sprawdzić w raporcie

1. W zakładce **Suites** albo **Behaviors** wejdź w dowolny test. Powinny być widoczne kroki `Given / When / Then`
2. Wejdź w test, który się nie powiódł. Powinien mieć załączniki: screenshot, wideo i `trace.zip`
3. Uruchom `pytest` drugi raz. Raport ma odzwierciedlać **tylko ostatni przebieg**, bez wyników z poprzedniego

Jeżeli wszystkie testy przejdą, nie zobaczysz żadnych załączników. To normalne, bo zapisują się tylko dla testów,
które się nie powiodły.

### Trace z raportu

Plik `trace.zip` pobierz z raportu i otwórz poleceniem:

```
playwright show-trace trace.zip
```

albo na stronie https://trace.playwright.dev

## 8. Test załączników dla testów wizualnych (jak „celowo wywalić" test)

Żeby zobaczyć, że w raporcie pojawiają się obrazy `actual`, `expected` i `diff`, trzeba spowodować różnicę wizualną.
Najprościej **uszkodzić wzorzec**, a nie kod testu. Poniżej przykład dla
`tests/steps/visual/test_product_tags_visual.py`.

1. Sprawdź, że wzorce są niezmienione (nic nie powinno się wyświetlić):
   ```
   git status tests/snapshots
   ```
2. Zamaluj czerwonym prostokątem lewą część wzorca (rozmiar obrazka się nie zmienia):
   ```
   python -c "from PIL import Image, ImageDraw; p=r'tests/snapshots/test_product_tags_visual/test_the_tags_tab_looks_as_expected/product_tags_tab[win32].png'; im=Image.open(p).convert('RGB'); ImageDraw.Draw(im).rectangle((0, 0, im.width // 3, im.height), fill='red'); im.save(p)"
   ```
3. Uruchom tylko ten scenariusz:
   ```
   pytest tests/steps/visual/test_product_tags_visual.py -k tags_tab_looks
   ```
   Test powinien się nie powieść na kroku „the tags tab matches the visual snapshot". Tak ma być
4. Otwórz raport i w tym teście sprawdź załączniki: `actual`, `expected` i `diff` (oraz screenshot, wideo i trace)
5. **Przywróć wzorzec z Gita (ważne):**
   ```
   git checkout -- tests/snapshots/test_product_tags_visual/test_the_tags_tab_looks_as_expected
   ```
   Potem `git status tests/snapshots` ma znów być pusty. Uruchom ten test jeszcze raz, powinien przejść.

## 9. Co czyści się przy każdym uruchomieniu

Każde nowe uruchomienie `pytest` zaczyna od czystych katalogów, więc stare pliki i stary raport nigdy nie mieszają się z nowymi.

| Katalog              | Kto czyści                                                  |
|----------------------|-------------------------------------------------------------|
| `allure-results`     | Allure (`--clean-alluredir` w `pytest.ini`)                 |
| `allure-report`      | hook `pytest_sessionstart` w `conftest.py`                  |
| `test-results`       | `pytest-playwright` (sam usuwa katalog na starcie sesji)    |
| `snapshot_failures`  | `pytest-playwright-visual-snapshot`                         |

Wniosek: nie trzymaj w tych katalogach niczego cennego.

## 10. Rozwiązywanie problemów

### 10.1. `ValueError: option names {'--alluredir'} already added`

**Objaw:** `pytest` kończy się od razu, jeszcze przed testami, długim błędem z tym komunikatem na końcu.

**Przyczyna:** zainstalowane są jednocześnie `allure-pytest` i `allure-pytest-bdd`. Oba pluginy rejestrują tę samą
opcję `--alluredir`.

**Rozwiązanie:**

```
pip uninstall allure-pytest
```

Zostaje samo `allure-pytest-bdd`. Sprawdź też, że w `requirements.txt` nie ma linii `allure-pytest==...`.

### 10.2. `'scoop' is not recognized as an internal or external command`

**Przyczyna:** Scoop to osobny menedżer pakietów, którego nie masz zainstalowanego.

**Rozwiązanie:** zainstaluj Allure CLI ręcznie (punkt 4) albo najpierw zainstaluj Scoop z PowerShella.

### 10.3. `'allure' is not recognized as an internal or external command`

**Przyczyny i rozwiązania:**

1. Allure CLI nie jest zainstalowane, wykonaj punkt 4
2. Katalog `bin` nie został dodany do `Path`, sprawdź zmienne środowiskowe
3. **Nie zamknąłeś terminala/IDE po dodaniu do `Path`.** Stare okna nie widzą zmiany. Otwórz nowe i spróbuj ponownie

### 10.4. `'java' is not recognized ...` albo Allure CLI nie startuje

**Przyczyna:** brak Javy lub nie jest w `PATH`.

**Rozwiązanie:** punkt 2. Po instalacji Javy otwórz nowy terminal.

### 10.5. Żółta linia „Allure CLI not found - report not generated"

To nie jest błąd testów. Oznacza tylko, że `allure` nie jest widoczne w `PATH`, więc `conftest.py` nie wygenerował
raportu. Wyniki są w `allure-results`, więc nadal można otworzyć je wtyczką IDE (punkt 5) albo po naprawieniu `PATH`
wykonać polecenie, które wypisała podpowiedź.

### 10.6. Brak załączników w raporcie

- Dla testów, które **przeszły**, załączników nie ma. To zamierzone (`retain-on-failure`, `only-on-failure`)
- Jeśli test się nie powiódł, a załączników brak: sprawdź, czy linie z `--tracing`, `--video` i `--screenshot` są w
  `addopts` i czy są **wcięte** (4 spacje)
- Sprawdź, czy w `conftest.py` są hooki z sekcji `ALLURE REPORT`

### 10.7. Raport nie odświeża się / widzę stare wyniki

- Otwierasz stary katalog `allure-report` albo stary raport w przeglądarce. Odśwież stronę lub otwórz raport ponownie
- Wtyczka IDE (`Serve`) buduje raport z aktualnych `allure-results`. Jeżeli wyniki są stare, uruchom `pytest` jeszcze raz

## 11. Podsumowanie zmian w repo

| Plik                | Zmiana                                                                                                            |
|---------------------|-------------------------------------------------------------------------------------------------------------------|
| `requirements.txt`  | `allure-pytest-bdd==2.16.2`, `allure-python-commons==2.16.2`, `attrs==26.1.0`                                     |
| `pytest.ini`        | w `addopts`: `--alluredir`, `--clean-alluredir`, `--tracing`, `--video`, `--screenshot`                           |
| `.gitignore`        | `allure-results`, `allure-report`, `test-results`                                                                 |
| `tests/conftest.py` | nowe importy oraz sekcja `ALLURE REPORT` (załączniki, czyszczenie raportu, generowanie raportu)                   |

Poza repo (na komputerze):

| Element                            | Uwagi                                                 |
|------------------------------------|-------------------------------------------------------|
| Java 8+                            | tylko dla Allure CLI, sprawdzenie: `java -version`    |
| Allure CLI                         | rozpakowane ręcznie, katalog `bin` dodany do `Path`   |
| Wtyczka IDE „Allure" (opcjonalnie) | otwieranie raportu prawym klikiem na `allure-results` |

## 12. Czego nie zrobiliśmy i co dalej

- **Historia uruchomień (trendy):** celowo pominięta. Wymagałaby zachowywania katalogu historii między uruchomieniami.
- **CI (np. GitHub Actions):** tam Allure CLI też wymaga Javy, trzeba ją doinstalować w kroku pipeline'u.
- **Bez Javy:** istnieje Allure 3 oparte o Node.js (`npm install -g allure`), ale w momencie pisania notatek było
  opisywane jako beta, a polecenia mogą się różnić od Allure 2. Alternatywa bez żadnych dodatkowych programów to
  `pytest-html`, ale z uboższym raportem.
- **Dodatkowe adnotacje Allure** (np. `@allure.feature`, linki do zgłoszeń błędów) można dodać później, jeśli raport
  ma być bardziej rozbudowany.
