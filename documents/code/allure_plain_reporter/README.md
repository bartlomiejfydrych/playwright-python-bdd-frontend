# `tests/allure_plain_reporter.py` – wyjaśnienie linia po linii

## Po co jest ten plik?

Raport Allure musi dostać od pytesta **wynik każdego testu**: nazwę, status, czas, etykiety, załączniki. Biblioteka
`allure-pytest-bdd` robi to tylko dla **scenariuszy BDD**. Twoje zwykłe testy (`tests/plain_playwright`) bez tego pliku
w ogóle nie trafiłyby do raportu.

Zwykły plugin `allure-pytest` nie wchodzi w grę, bo oba pluginy definiują opcję `--alluredir` i nie da się ich
zainstalować razem. Ten plik jest więc **małym, własnym pluginem**, który:

1. otwiera wynik testu przed jego startem,
2. po każdej fazie (setup, call, teardown) ustawia status,
3. na końcu zapisuje wynik do pliku,

i robi to przez **ten sam obiekt `AllureLifecycle`**, którego używa `allure-pytest-bdd`. Dzięki temu załączniki dodawane
w `tests/conftest.py` (trace, wideo, screenshot) mają „otwarty” wynik, do którego mogą się przypiąć. Bez tego
`allure.attach` kończył błędem `KeyError: None`.

```
pytest_runtest_setup   → otwórz wynik testu (nazwa, etykiety, parametry)
   ↓
test działa            → załączniki z conftest.py i z testów trafiają do tego wyniku
   ↓
pytest_runtest_makereport (3×: setup, call, teardown) → ustaw status
   ↓
po teardown            → zapisz wynik do allure-results
```

---

## 1. Importy

```python
import re
from pathlib import Path
```

- `re` – wyrażenia regularne (do poprawiania nazw testów),
- `Path` – operacje na ścieżkach.

```python
import pytest
from typing import Any
```

- `pytest` – typy (`pytest.Item`, `pytest.Config`) i dekoratory hooków,
- `Any` – „dowolny typ” w podpowiedziach typów.

```python
from allure_commons.lifecycle import AllureLifecycle
```

`AllureLifecycle` to obiekt zarządzający cyklem życia wyniku: tworzenie, aktualizowanie, zapis.

```python
from allure_commons.model2 import Label, Parameter, Status
```

Klasy modelu danych Allure:

- `Label` – etykieta (np. epic, tag, suite),
- `Parameter` – parametr testu (nazwa i wartość),
- `Status` – status (`PASSED`, `FAILED`, `BROKEN`, `SKIPPED`).

```python
from allure_commons.types import AttachmentType, LabelType
```

- `AttachmentType` – typy załączników (tu użyty tekst),
- `LabelType` – nazwy standardowych etykiet (`EPIC`, `SUITE`, `TAG`...).

```python
from allure_commons.utils import host_tag, md5, now, platform_label, represent, thread_tag, uuid4
```

Małe funkcje pomocnicze:

| Funkcja            | Co zwraca                                     |
|--------------------|-----------------------------------------------|
| `host_tag()`       | nazwa komputera                               |
| `thread_tag()`     | identyfikator procesu i wątku                 |
| `md5(...)`         | skrót MD5 z podanych tekstów                  |
| `now()`            | aktualny czas w formacie Allure (milisekundy) |
| `platform_label()` | opis wersji Pythona/platformy                 |
| `represent(x)`     | czytelny tekst opisujący wartość              |
| `uuid4()`          | losowy, unikalny identyfikator                |

```python
from allure_pytest_bdd.pytest_bdd_listener import PytestBDDListener
```

Klasa „nasłuchiwacza” z `allure-pytest-bdd`. Ten plugin jest **właścicielem** obiektu `lifecycle`, a Twój plugin go od
niego pożycza.

```python
from allure_pytest_bdd.utils import (
    attach_data, get_allure_labels, get_allure_links,
    get_allure_title_of_test, get_pytest_report_status,
    get_scenario_status_details, iter_pytest_tags,
)
```

Gotowe funkcje z `allure-pytest-bdd`, żeby nie pisać ich od nowa:

| Funkcja                       | Zadanie                                                   |
|-------------------------------|-----------------------------------------------------------|
| `attach_data`                 | dołącza do wyniku tekst jako załącznik                    |
| `get_allure_labels`           | etykiety dodane dekoratorami `@allure.epic(...)` itp.     |
| `get_allure_links`            | linki dodane w testach                                    |
| `get_allure_title_of_test`    | tytuł z `@allure.title(...)`                              |
| `get_pytest_report_status`    | zamienia wynik pytesta na `Status` Allure                 |
| `get_scenario_status_details` | komunikat błędu i ślad stosu                              |
| `iter_pytest_tags`            | zamienia znaczniki pytesta (`@pytest.mark.smoke`) na tagi |

---

## 2. Komentarz „NOTE FOR ME”

Blok komentarza (po polsku) powtarza to, co jest na początku tego dokumentu: dlaczego ten plik istnieje, dlaczego nie ma
`allure-pytest` i że plugin rejestruje się w `tests/conftest.py`. Plugin **nic nie robi** dla scenariuszy BDD ani wtedy,
gdy nie podasz `--alluredir`.

---

## 3. Stałe

```python
PLAIN_EPIC = "Plain Playwright"
PLAIN_TAG = "plain"
```

- Wszystkie zwykłe testy trafią w raporcie do jednej grupy („epic”) o nazwie *Plain Playwright*,
- każdy dostanie też tag `plain`, po którym można je odfiltrować w raporcie.

---

## 4. Funkcja `_humanize`

```python
def _humanize(text: str) -> str:
    """'test_login_with_valid_credentials' -> 'Login with valid credentials'."""
```

Zamienia nazwę funkcji na czytelny tytuł.

```python
    text = re.sub(r"^test_", "", text).replace("_", " ").strip()
```

Krok po kroku:

1. `re.sub(r"^test_", "", text)` – usuwa `test_` **z początku** nazwy (`^` oznacza początek),
2. `.replace("_", " ")` – podkreślniki na spacje,
3. `.strip()` – usuwa spacje z brzegów.

```python
    return text[:1].upper() + text[1:]
```

Pierwsza litera wielka, reszta bez zmian. `text[:1]` to pierwszy znak (dla pustego tekstu po prostu pusty, bez błędu),
`text[1:]` to reszta. Nie użyto `.capitalize()`, bo ono zmienia resztę liter na małe, a tutaj skróty (np. `API`) mają
zostać.

Przykład: `test_login_with_valid_credentials` → `Login with valid credentials`.

---

## 5. Funkcja `_param_value`

```python
def _param_value(value: object) -> str:
```

Zamienia wartość parametru testu na tekst do raportu.

```python
    if callable(value) and hasattr(value, "__name__"):
    return value.__name__
return represent(value)
```

- `callable(value)` – wartość jest funkcją (da się ją wywołać),
- `hasattr(value, "__name__")` – ma nazwę,
- wtedy używamy **nazwy** funkcji, np. `get_account_password`,
- w innym wypadku `represent(value)`.

Powód (z komentarza): domyślny zapis funkcji zawiera adres w pamięci (`<function ... at 0x...>`), który zmienia się przy
każdym uruchomieniu. Przez to test dostawałby za każdym razem inny identyfikator historii i Allure nie mógłby śledzić
jego wyników w czasie.

---

## 6. Klasa `PlainTestAllureReporter`

```python
class PlainTestAllureReporter:
    """Reports plain (non-BDD) pytest tests to Allure, next to the BDD scenarios."""
```

Zwykła klasa, w której metody o nazwach `pytest_...` są hookami. Pytest wywoła je, gdy obiekt tej klasy zostanie
zarejestrowany (robi to `pytest_configure` w `conftest.py`).

### Konstruktor

```python
    def __init__(self, config: pytest.Config) -> None:
    self._config = config
    self._lifecycle: AllureLifecycle | None = None
    self._lifecycle_searched = False
    self._uuids: dict[str, str] = {}
    self._host = host_tag()
    self._thread = thread_tag()
```

| Pole                  | Do czego                                                                         |
|-----------------------|----------------------------------------------------------------------------------|
| `_config`             | konfiguracja pytesta, potrzebna do znalezienia innych pluginów                   |
| `_lifecycle`          | tu wyląduje pożyczony `AllureLifecycle` (na początku brak)                       |
| `_lifecycle_searched` | flaga „już szukałem”, żeby przeszukiwać pluginy tylko raz                        |
| `_uuids`              | słownik: identyfikator testu w pytest (`nodeid`) → identyfikator wyniku w Allure |
| `_host`, `_thread`    | wartości dla etykiet, liczone raz                                                |

`AllureLifecycle | None` znaczy „obiekt lifecycle albo brak”.

### Szukanie lifecycle

```python
    def _get_lifecycle(self) -> AllureLifecycle | None:
    if not self._lifecycle_searched:
        self._lifecycle_searched = True
        for plugin in self._config.pluginmanager.get_plugins():
            if isinstance(plugin, PytestBDDListener):
                self._lifecycle = plugin.lifecycle
                break
    return self._lifecycle
```

- Przy pierwszym wywołaniu przegląda **wszystkie zarejestrowane pluginy** i szuka tego, który jest `PytestBDDListener`,
- jeśli znajdzie, bierze jego `lifecycle` i przerywa pętlę (`break`),
- flaga sprawia, że przeszukiwanie robi się raz, nawet gdy nic nie znaleziono,
- bez `--alluredir` `allure-pytest-bdd` nie rejestruje nasłuchiwacza, więc wynik to `None`, a cały plugin zostaje
  bezczynny.

---

## 7. Hook `pytest_runtest_setup` – otwarcie wyniku

```python
    @pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(self, item: pytest.Item) -> None:
```

- `@pytest.hookimpl(tryfirst=True)` – ten hook ma być wywołany **jako jeden z pierwszych**. Wynik testu musi istnieć,
  zanim ruszą fixture'y (a one mogą już coś załączać),
- `item` to aktualnie przygotowywany test.

```python
        lifecycle = self._get_lifecycle()
if lifecycle is None:
    return
```

Brak lifecycle (nie podano `--alluredir`) oznacza, że nic nie robimy.

```python
        if not isinstance(item, pytest.Function) or hasattr(item.obj, "__scenario__"):
    return
```

Pomijamy:

- elementy, które nie są zwykłą funkcją testową (`isinstance`; komentarz mówi, że to zarazem zawęża typ dla IDE, bo
  tylko `pytest.Function` ma pole `originalname`),
- scenariusze BDD, które pytest-bdd oznacza atrybutem `__scenario__`. Te obsługuje `allure-pytest-bdd`, więc dublowanie
  wyników byłoby błędem.

### Nazwy

```python
        module_path = item.nodeid.split("::")[0]
```

`nodeid` wygląda np. tak: `tests/plain_playwright/functional/test_login.py::test_login[abc]`. Dzielimy po `::` i
bierzemy pierwszą część, czyli ścieżkę pliku.

```python
        parts = Path(module_path).parts
```

Krotka kolejnych elementów ścieżki: `('tests', 'plain_playwright', 'functional', 'test_login.py')`.

```python
        module_title = _humanize(Path(module_path).stem)
```

`.stem` to nazwa pliku bez rozszerzenia (`test_login`), a po `_humanize` zostaje `Login`.

```python
        function_name = item.originalname or item.name
full_name = f"{module_path}::{function_name}"
```

- `originalname` to nazwa funkcji **bez** dopisku parametrów (`test_login`), a `name` zawiera dopisek
  (`test_login[abc]`). `or` użyje drugiej wartości, gdy pierwsza jest pusta,
- `full_name` to np. `tests/.../test_login.py::test_login`.

### Parametry i tytuł

```python
        callspec: Any = getattr(item, "callspec", None)
params = dict(callspec.params) if callspec is not None else {}
```

`callspec` istnieje tylko dla testów **sparametryzowanych** (`@pytest.mark.parametrize`). `getattr(..., None)` daje
`None`, gdy go brak. Adnotacja `Any` jest dla IDE (komentarz wspomina PyCharma). `params` to słownik `nazwa → wartość`
albo pusty.

```python
        title = get_allure_title_of_test(item, params) or _humanize(function_name)
if callspec is not None:
    title = f"{title} [{callspec.id}]"
```

Tytuł to ten z `@allure.title(...)`, a gdy go nie ma, czytelna wersja nazwy funkcji. Dla testów parametryzowanych
dopisujemy identyfikator przypadku w nawiasach.

### Identyfikatory

```python
        uuid = uuid4()
self._uuids[item.nodeid] = uuid
```

Losowy identyfikator wyniku, zapamiętany w słowniku. Przyda się w hooku `makereport`, który dostanie ten sam `item`, ale
nie ma jak przekazać zmiennej.

```python
        test_case_id = md5(full_name)
```

Stały identyfikator przypadku testowego (to samo dla każdego uruchomienia).

```python
        parameters = [Parameter(name=name, value=_param_value(value)) for name, value in params.items()]
```

Lista obiektów `Parameter` do raportu (list comprehension, czyli lista budowana jednym wyrażeniem).

### Zapisanie danych w wyniku

```python
        with lifecycle.schedule_test_case(uuid=uuid) as test_result:
```

`schedule_test_case` tworzy nowy, nierozpoczęty wynik, a `with` daje do niego dostęp wewnątrz bloku. Po wyjściu z bloku
zmiany są zapisane w obiekcie lifecycle.

| Linia                                                 | Znaczenie                                                                                                               |
|-------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------|
| `test_result.fullName = full_name`                    | pełna nazwa                                                                                                             |
| `test_result.titlePath = [*parts[:-1], module_title]` | ścieżka tytułów do drzewka w raporcie: katalogi plus tytuł modułu (`[*lista, element]` rozwija listę i dokłada element) |
| `test_result.name = title`                            | nazwa widoczna w raporcie                                                                                               |
| `test_result.start = now()`                           | czas startu                                                                                                             |
| `test_result.testCaseId = test_case_id`               | id przypadku                                                                                                            |
| `test_result.historyId = ...`                         | id do historii (patrz niżej)                                                                                            |
| `test_result.parameters.extend(parameters)`           | parametry                                                                                                               |
| `test_result.links.extend(get_allure_links(item))`    | linki z dekoratorów                                                                                                     |

**`historyId`:**

```python
f"{test_case_id}.{md5(*(p.value for p in sorted(parameters, key=lambda p: p.name)))}"
```

Składa się z identyfikatora przypadku, kropki i skrótu z wartości parametrów posortowanych po nazwie. Dzięki temu ten
sam test z tymi samymi parametrami ma **zawsze to samo id**, więc Allure potrafi pokazać jego historię i trendy.
Sortowanie gwarantuje stałą kolejność.

### Etykiety

```python
            test_result.labels.extend([
    Label(name=LabelType.HOST, value=self._host),
    Label(name=LabelType.THREAD, value=self._thread),
    Label(name=LabelType.FRAMEWORK, value="pytest"),
    Label(name=LabelType.LANGUAGE, value=platform_label()),
    Label(name=LabelType.EPIC, value=PLAIN_EPIC),
    Label(name=LabelType.FEATURE, value=module_title),
    Label(name=LabelType.PARENT_SUITE, value=PLAIN_EPIC),
    Label(name=LabelType.SUITE, value=module_title),
    Label(name=LabelType.TAG, value=PLAIN_TAG),
])
```

Etykiety informacyjne (komputer, wątek, framework, język) i **etykiety grupujące**:

| Zakładka raportu | Hierarchia                                             |
|------------------|--------------------------------------------------------|
| Behaviors        | epic *Plain Playwright* → feature (nazwa modułu)       |
| Suites           | parent suite *Plain Playwright* → suite (nazwa modułu) |

W ten sposób zwykłe testy są w raporcie osobno od scenariuszy BDD, ale wyglądają podobnie.

```python
            test_result.labels.extend(get_allure_labels(item))
test_result.labels.extend(Label(name=name, value=value) for name, value in iter_pytest_tags(item))
```

Dokłada etykiety z dekoratorów `@allure...` oraz **znaczniki pytesta** (`smoke`, `negative`, `visual`...) jako tagi,
więc możesz je filtrować w raporcie.

---

## 8. Hook `pytest_runtest_makereport` – status i zapis

```python
    @pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(self, item: pytest.Item, call: pytest.CallInfo):
```

Pytest wywołuje ten hook **trzy razy dla każdego testu**: po fazie `setup`, `call` (właściwy test) i `teardown`.
`hookwrapper=True` oznacza, że kod przed `yield` działa wcześniej, a po `yield` dopiero gdy raport jest gotowy.

```python
        report = (yield).get_result()
```

`yield` zwraca obiekt wyniku hooka, a `.get_result()` wyciąga z niego gotowy `TestReport` (zawiera m.in. `report.when`,
czyli którą fazę opisuje).

```python
        uuid = self._uuids.get(item.nodeid)
lifecycle = self._get_lifecycle()
if uuid is None or lifecycle is None:
    return
```

Brak zapamiętanego identyfikatora oznacza, że to nie jest zwykły test (np. scenariusz BDD), więc kończymy.

```python
        excinfo = call.excinfo
status = get_pytest_report_status(report, excinfo)
status_details = get_scenario_status_details(report, excinfo)
```

- `excinfo` to informacje o ewentualnym wyjątku,
- `status` – status w formacie Allure,
- `status_details` – komunikat i ślad stosu błędu.

### Reguły statusu

Komentarz: te same reguły co w `allure-pytest-bdd`. **Pierwsza porażka wygrywa, a późniejsza faza może tylko pogorszyć
wynik.**

```python
        with lifecycle.update_test_case(uuid=uuid) as test_result:
    if test_result:
```

`update_test_case` pozwala zmienić już istniejący wynik. Warunek chroni przed `None`.

| Faza       | Co się dzieje                                                                                 |
|------------|-----------------------------------------------------------------------------------------------|
| `setup`    | zawsze zapisuje status i szczegóły (np. błąd w fixture albo pominięcie)                       |
| `call`     | zapisuje, **tylko jeśli** nie ma jeszcze statusu albo jest `PASSED` (czyli setup nie zawiódł) |
| `teardown` | jeśli test dotąd przechodził, a sprzątanie zgłosiło `FAILED`/`BROKEN`, status się pogarsza    |

W fazie `teardown` dodatkowo:

```python
                    if report.caplog:
    attach_data(lifecycle, report.caplog, "log", AttachmentType.TEXT, None)
if report.capstdout:
    attach_data(lifecycle, report.capstdout, "stdout", AttachmentType.TEXT, None)
if report.capstderr:
    attach_data(lifecycle, report.capstderr, "stderr", AttachmentType.TEXT, None)
test_result.stop = now()
```

Dołącza do wyniku logi, `stdout` i `stderr` (tylko jeśli coś w nich jest, bo pusty tekst jest „fałszywy”) i zapisuje
czas końca testu.

### Zapis wyniku

```python
        if report.when == "teardown":
    lifecycle.write_test_case(uuid=uuid)
    del self._uuids[item.nodeid]
```

Po ostatniej fazie wynik jest **zapisywany do pliku w `allure-results`**, a wpis ze słownika usuwany (`del`), żeby
słownik nie rósł.

---

## 9. Jak współgra z `tests/conftest.py`

Kolejność przy jednym teście, z uwzględnieniem obu plików:

```
setup:    PlainTestAllureReporter otwiera wynik   (tryfirst)
          conftest: zapamiętanie listy plików
          fixture'y (auth_session, logged_in_page ...)
call:     test
          makereport(call)     → status
teardown: zamknięcie kontekstu Playwrighta (powstają trace, wideo, screenshot)
          conftest: allure.attach.file(...)   ← wynik jest jeszcze otwarty
          makereport(teardown) → status, logi, czas końca, zapis do pliku
```

Załączniki z `conftest.py` zdążą dołączyć się do wyniku, bo zapis (`write_test_case`) następuje dopiero w `makereport`
po teardownie.

## 10. Na co uważać

- **Plugin używa wewnętrznych elementów `allure-pytest-bdd`** (`PytestBDDListener`, moduł `allure_pytest_bdd.utils`).
  Nie są one udokumentowanym publicznym API, więc po aktualizacji biblioteki mogą się zmienić. W `requirements.txt` masz
  przypięte `allure-pytest-bdd==2.16.2`, co ogranicza ryzyko. Po podniesieniu wersji warto uruchomić testy i sprawdzić,
  czy zwykłe testy nadal są w raporcie.
- **Tytuły parametryzowanych testów zależą od `callspec.id`.** Zmiana identyfikatora zmienia tytuł, ale nie `historyId`.
  Historia testu zostaje zachowana, bo jest liczona z wartości parametrów.
- **Brak `--alluredir` oznacza brak raportu bez żadnego komunikatu.** To zamierzone (plugin „nic nie robi”), ale dobrze
  o tym pamiętać, gdybyś kiedyś usunął flagę z `pytest.ini`.