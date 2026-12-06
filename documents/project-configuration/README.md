# 🛠️Konfiguracja projektu – notatki

# 📑Spis treści

1. [🔧Konfiguracja](#konfiguracja)
   - [Python – Instalacja](#python--instalacja)
   - [IDE PyCharm  – Instalacja](#ide-pycharm--instalacja)
   - [GitHub – Tworzenie i klonowanie repozytorium](#github--tworzenie-i-klonowanie-repozytorium)
   - [Dependencies – Instalacja](#dependencies--instalacja)
   - [Allure CLI – Instalacja](#allure-cli--instalacja)
   - [Dalsze kroki — rozpoczęcie pisania testów](#dalsze-kroki--rozpoczęcie-pisania-testów)
2. [🧩Dodatkowe](#dodatkowe)
   - [Typo — Poprawienie błędów w tekście dla plików (głównie Markdown) pisanych w języku polskim](#typo--poprawienie-błędów-w-tekście-dla-plików-głównie-markdown-pisanych-w-języku-polskim)
   - [Markdown — wyłączenie podkreślania błędów we fragmentach kodu](#markdown--wyłączenie-podkreślania-błędów-we-fragmentach-kodu)
3. [🔌Pluginy do IDE](#pluginy-do-ide)
   - [Rainbow Brackets](#rainbow-brackets)
   - [Allure Report](#allure-report)
4. [📚Dependencies — Opis](#dependencies--opis)
   - [python-dotenv](#python-dotenv)
   - [pytest-playwright](#pytest-playwright)
   - [pytest-bdd](#pytest-bdd)
   - [playwright install](#playwright-install)
   - [Faker](#faker)
   - [pytest-playwright-visual-snapshot](#pytest-playwright-visual-snapshot)
   - [allure-pytest-bdd](#allure-pytest-bdd)
   - [Allure CLI](#allure-cli)

---

# 🔧Konfiguracja

## Python – Instalacja

1. Wchodzimy na stronę: https://www.python.org/
2. Klikamy `Downloads`
3. Klikamy `Download Python install manager`
4. Po uruchomieniu programu w konsoli na wszystko najlepiej wpisać `y`

## IDE PyCharm  – Instalacja

1. Wchodzimy na stronę: https://www.jetbrains.com/pycharm/
2. Klikamy `Download`
3. Klikamy `Download`
4. Instalujemy, klikając `Dalej`, `Dalej`…
5. Zaznaczamy dodatkowe opcje:
    - `Create Desktop Shortcut`
    - `Update PATH Variable (restart needed)`
    - Create Associations: `.py`

## GitHub – Tworzenie i klonowanie repozytorium

1. Wchodzimy na **GitHub** i dodajemy **nowe repozytorium**:
    - Nazwa
    - Opis
    - Szablon `.gitignore` → Język: Python
    - README.md
2. Kopiujemy **URL** naszego repozytorium
3. Wracamy do IDE i klikamy **klonowanie repozytorium**:
   - Obok `hamburger menu` klikamy na `nazwę projektu`, aby ją rozwinąć
   - W rozwiniętym menu klikamy `Clone Repository...`
4. Tworzymy **pusty katalog** z nazwą repozytorium i do niego **klonujemy**:
   - Po wklejeniu **URL** do `pierwszego pola` powinna się w `ścieżce` dopisać nazwa repo na podstawie której zostanie utworzony katalog
5. W pliku `.gitignore` odkomentować linię z `.idea`
6. Możemy zaczynać pracę od uzupełnienia naszego `README.md`

## Dependencies – Instalacja

### Rozwiązywanie problemów

#### Problem: `python -m venv venv` → „The system cannot find the file ...\WindowsApps\python.exe" (Windows, CMD)

**Przyczyna**
W PATH pierwszy był martwy alias `python.exe` (oraz `python3.exe`) w `%LOCALAPPDATA%\Microsoft\WindowsApps`. Prawdziwy Python 3.14.5 (Python install manager) leżał w `%LOCALAPPDATA%\Python\bin`, ale stał w PATH dalej, więc alias go przesłaniał. Prawdopodobnie alias został po aktualizacji managera (to przypuszczenie, nie potwierdzone).

**Diagnoza**
```
where python
py --version
python --version
py --list
dir %LOCALAPPDATA%\Microsoft\WindowsApps\python*
```
Objaw: `py` działał, `python` nie, a `where python` zwracał najpierw ścieżkę z `WindowsApps`.

**Obejście (działa od ręki)**
```
py -m venv venv
```

**Kroki, które nie rozwiązały problemu**
1. `py install --refresh` i `py install --configure` (bez błędów, ale alias nadal martwy).
2. Wyłączenie aliasów `python.exe` i `python3.exe` w Ustawienia → Aplikacje → Ustawienia zaawansowane aplikacji → Aliasy wykonywania aplikacji. Wyłączenie nie usuwa samych plików, więc `where` nadal je widział.

**Rozwiązanie**
```
del "%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe"
del "%LOCALAPPDATA%\Microsoft\WindowsApps\python3.exe"
```
Po otwarciu nowego CMD: `where python` zwraca tylko `...\AppData\Local\Python\bin\python.exe`, a `python --version` zwraca `Python 3.14.5`.

**Gdyby wróciło**
Uruchom `py install --refresh`, sprawdź `where python` i w razie potrzeby powtórz usunięcie plików. Do tego czasu `py -m venv venv` działa niezależnie od aliasów.

**Dalsze kroki w projekcie**
```
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install pytest-playwright pytest-bdd
playwright install
```
Dodaj `venv/` do `.gitignore`.

### Kroki

1. Zanim zainstalujemy cokolwiek, warto stworzyć **virtual environment** — izoluje zależności projektu od reszty systemu:
   - Otwieramy konsolę w katalogu z projektem
   - Używamy polecenia:
     ```bash
     python -m venv venv
     ```
   - Powinien po tym zostać utworzony w naszym projekcie katalog `venv`
   - Zgodnie z templatką `.gitignore` dla języka Python powinien on być **ignorowany**
2. Aktywujemy w PyCharm interpreter folderu `venv`:
   - `Hamburger menu` → `Settings...` → `Python` → `Interpreter`
   - Klikamy `Add Interpreter` → `Add Local Interpreter`
   - Zaznaczamy radiobutton `Select Existent`
   - I wybieramy ten, który używa w ścieżce `...\venv\Scripts\...`
3. Ustawiamy by w PyCharm uruchamiał się prawidłowy terminal, w prawidłowej lokalizacji projektu, z prawidłowymi ustawieniami
   i bez błędów:
   - `Hamburger menu` → `Settings...` → `Tools` → `Terminal`
   - `Project Settings` → `Start directory:` *<Tu powinna być ścieżka do naszego projektu>*
   - `Application Settings` → `Shell path:` → Wybieramy z listy: `C:\WINDOWS\system32\cmd.exe`  
     Dlaczego CMD, a nie PowerShell? Bo nie mogłem w nim ustawić ścieżki projektu oraz domyślnie blokuje wiele skryptów.  
     A CMD jest bardziej "otwarte" i po prostu działa.
   - Jeżeli po otwarciu terminalu w PyCharm widzimy coś takiego bez błędów, to znaczy, że jest okej:  
     ```bash
     Microsoft Windows [Version 10.0.26200.8457]
     (c) Microsoft Corporation. Wszelkie prawa zastrzeżone.
     
     (venv) D:\[1]-Projekty\requests-python-api>
     ```
4. Otwieramy prawidłowo już ustawiony **Terminal CMD** w naszym projekcie w PyCharm
5. Aktywujemy **venv** tym poleceniem w naszym Terminalu CMD:
   ```bash
   venv\Scripts\activate.bat
   ```
6. Aktualizujemy **pip**, czyli menadżer pakietów Pythona:  
   `python -m pip install --upgrade pip`  
   Poszczególne części:
   - **`python -m pip`** uruchamia `pip` jako moduł interpretera Pythona, który jest aktualnie aktywny.
     Dzięki temu masz pewność, że pakiety trafią do właściwego środowiska (u Ciebie do `venv`), a nie do innej instalacji Pythona.
     Samo `pip` też zwykle działa, ale przy kilku wersjach Pythona w systemie łatwo o pomyłkę.
   - **`install`** to komenda instalacji pakietów.
   - **`--upgrade`** oznacza, że jeśli pakiet jest już zainstalowany, ma zostać zaktualizowany do nowszej wersji.
   - **`pip`** to nazwa pakietu do zaktualizowania. Tutaj `pip` aktualizuje sam siebie.
   
   Świeżo utworzony `venv` zawiera zwykle wersję `pip` dołączoną do Pythona, która bywa już trochę stara. Nowsza wersja
   lepiej radzi sobie z rozwiązywaniem zależności i pobieraniem gotowych paczek binarnych (wheels).
7. Instalujemy następujące **dependencies**:
   - **python-dotenv** – Odczytywanie danych z pliku `.env` (`pip install python-dotenv`)
   - **pytest-playwright** – To oficjalny plugin. Sam ściąga `playwright` i `pytest` oraz `pytest-base-url`,
     więc nie instalujesz ich osobno. Dostajesz gotowe fixture'y (`page`, `context`, `browser`) i opcje CLI,
     np. `--headed`, `--browser firefox`, `--base-url`, `--tracing`, `--video`.
   - **pytest-bdd** – To obsługa plików `.feature` (Gherkin) w pytest. Kroki możesz pisać jako zwykłe funkcje i wstrzykiwać do nich fixture `page` z Playwrighta.
   - **playwright install** – Pobiera binaria przeglądarek (Chromium, Firefox, WebKit). To osobny krok, bo `pip` ich nie instaluje. Możesz też podać konkretną: `playwright install chromium`.
   - **Faker** – Generator danych testowych (`pip install Faker`)
   - **pytest-playwright-visual-snapshot** – Plugin **pytesta** umożliwiający wykonywanie i porównywanie screenów (`pip install pytest-playwright-visual-snapshot`)
   - **allure-pytest-bdd** – Plugin **pytesta** integrujący **Allure Report** z `pytest-bdd`. Zapisuje wyniki testów
     (kroki `Given/When/Then`, statusy, załączniki) do katalogu `allure-results` (`pip install allure-pytest-bdd`).
     - Sam **nie generuje raportu HTML**. Do tego potrzebny jest osobny program **Allure CLI**, którego nie instaluje
       się przez `pip` (patrz: [Allure CLI – Instalacja](#allure-cli--instalacja))
     - **Nie instalujemy go razem z `allure-pytest`**. Oba pluginy rejestrują opcję `--alluredir` i `pytest` zgłosi błąd
       `ValueError: option names {'--alluredir'} already added`. Do `pytest-bdd` wystarczy samo `allure-pytest-bdd`
     - Razem z nim `pip` doinstaluje automatycznie m.in. `allure-python-commons` (wspólny kod Allure) oraz `attrs`
8. Po instalacji generujemy plik z zależnościami (To taki odpowiednik `pom.xml` z Javy):
   ```bash
   pip freeze > requirements.txt
   ```
   Dzięki temu ktoś inny (lub CI/CD) instaluje wszystko jedną komendą:
   ```bash
   pip install -r requirements.txt
   ```
9. Dodajemy do Git plik `requirements.txt` i pushujemy
10. Możemy **rozpocząć pisanie testów**

## Allure CLI – Instalacja

Pluginy z `pip` (`allure-pytest-bdd`) zapisują tylko surowe wyniki do katalogu `allure-results`. Raport HTML generuje
osobny program **Allure CLI**. Wymaga on **Javy** (JRE 8 lub nowszej).

1. Sprawdzamy, czy mamy Javę:
   ```bash
   java -version
   ```
   Jeżeli komenda nie jest rozpoznawana, instalujemy JRE/JDK (np. Temurin z `adoptium.net` albo Amazon Corretto)
   i otwieramy terminal ponownie
2. Wchodzimy na stronę wydań Allure 2: https://github.com/allure-framework/allure2/releases
3. Pobieramy najnowszy plik `allure-<wersja>.zip`
4. Rozpakowujemy go w stałe miejsce, np. `C:\Tools\allure`  
   W środku powinien być katalog `bin` z plikiem `allure.bat`
5. Dodajemy katalog `bin` do zmiennej `Path` użytkownika:
   - `Start` → `Edytuj zmienne środowiskowe systemu` → `Zmienne środowiskowe`
   - `Path` → `Edytuj` → `Nowy` → wklejamy ścieżkę, np. `C:\Tools\allure\bin` → `OK`
6. **Zamykamy i otwieramy ponownie** terminal oraz IDE. Stare okna nie widzą nowego `PATH`
7. Sprawdzamy instalację:
   ```bash
   allure --version
   ```
   Powinien się pojawić numer wersji, np. `2.46.2`

**Alternatywa: Scoop**  
Można też użyć `scoop install allure`, ale wymaga to wcześniej zainstalowanego **Scoop** (instaluje się go z PowerShella).
Bez niego komenda `scoop` zwraca błąd `'scoop' is not recognized as an internal or external command`.
Dla jednego narzędzia ręczna instalacja jest prostsza.

## Dalsze kroki — rozpoczęcie pisania testów

Dalsze kroki opisujące jak rozpocząć pisanie testów znajdują się w:  
📁requests-python-api (główny katalog projektu)  
&emsp;📁documents  
&emsp;&emsp;📁notes  
&emsp;&emsp;&emsp;📂tests-playwright-bdd

---

# 🧩Dodatkowe

## Typo — Poprawienie błędów w tekście dla plików (głównie Markdown) pisanych w języku polskim

1. Klikamy `Hamburger Menu` w lewym, górnym rogu
2. Klikamy `File`
3. Klikamy `Settings`
4. Rozwijamy `Editor`
5. Klikamy `Natural Languages`
6. Klikamy `+`
7. Szukamy na liście `Polski`
8. Klikamy `Apply`
9. Klikamy `OK`

## Markdown — wyłączenie podkreślania błędów we fragmentach kodu

1. Dodajemy blok kodu z błędem np. `print("czesć World")`
2. Najeżdżamy kursorem na podkreślone słowo `czesć`
3. Po najechaniu powinno pojawić się okno z propozycją poprawy
4. Klikamy `More actions...`
5. Klikamy `Hide problems in code fences`  
   Po najechaniu na tę opcję widzimy podpowiedź, że dotyczy to tylko **Markdown**
6. Gdybyśmy chcieli to cofnąć to komunikat podpowie nam takie coś:  
   `Problem highlighting for fenced code blocks in Markdown is disabled. You can enable it in the settings under Languages and Frameworks | Markdown.`
7. Może być tak, że Git będzie chciał dodać i pushnąć plik `markdown.xml`. Dodajemy i pushujemy

---

# 🔌Pluginy do IDE

## Rainbow Brackets

### 🌈 Rainbow Brackets – Wtyczka do podświetlania nawiasów w IDE JetBrains

**Rainbow Brackets** to wtyczka do **IntelliJ IDEA**, **PyCharm**, **WebStorm**, **Android Studio** i innych IDE
z rodziny **JetBrains**, która podświetla nawiasy w różnych kolorach, ułatwiając analizę kodu.

### 📌 Kluczowe funkcje wtyczki Rainbow Brackets
✅ **Kolorowe podświetlanie nawiasów** – różne poziomy zagnieżdżenia otrzymują różne kolory.  
✅ **Obsługa wielu języków programowania** – działa m.in. w **Java, Python, JavaScript, Kotlin, HTML, XML, JSON** i wielu innych.  
✅ **Łatwa identyfikacja błędów** – pomaga znaleźć brakujące lub źle zamknięte nawiasy.  
✅ **Dostosowywanie kolorów** – użytkownik może zmieniać schemat kolorów według własnych preferencji.  
✅ **Wsparcie dla ciemnych i jasnych motywów**.  
✅ **Współpraca z innymi wtyczkami** – działa z **Material Theme UI, Atom Material Icons**, itp.

### 📦 Instalacja
1️⃣ **Otwórz:** `File → Settings → Plugins` (lub `Ctrl + Alt + S`).  
2️⃣ **Wyszukaj:** "Rainbow Brackets" w zakładce **Marketplace**.  
3️⃣ **Kliknij:** **Install**, a następnie **Restart IDE**.

### 🎨 Przykład działania i dostosowanie kolorów

Przed instalacją:
```java
public void exampleMethod() {
    if (condition) {
        while (true) {
            doSomething();
        }
    }
}
```

Po instalacji **Rainbow Brackets**:
- `{ }`, `[ ]`, `( )` będą miały różne kolory, zależnie od poziomu zagnieżdżenia.

Możesz edytować kolory w **File → Settings → Editor → Color Scheme → Rainbow Brackets**.

### 🎯 Dlaczego warto używać Rainbow Brackets?
🔹 Zwiększa **czytelność kodu** w dużych projektach.  
🔹 Pomaga znaleźć **brakujące lub nadmiarowe nawiasy**.  
🔹 Przyspiesza **debugowanie** i **analizę kodu**.  
🔹 Jest **prosta w użyciu** i nie wpływa na wydajność IDE.

## Allure Report

### 📊 Allure Report – Wtyczka

**Allure Report** to **zaawansowane narzędzie do generowania raportów testowych**. Wtyczka **Allure Plugin** dla
IDE JetBrains integruje Allure z IDE, umożliwiając szybkie generowanie, przeglądanie i analizowanie raportów
bez wychodzenia z IDE.

### 📌 Co robi wtyczka Allure Report?
✅ **Integruje raporty Allure z IDE** – pozwala otwierać i analizować wyniki testów bez wychodzenia z IDE.  
✅ **Dodaje nową zakładkę "Allure"**, w której można wizualizować raporty w graficznej formie.  
✅ **Automatycznie wykrywa katalog `allure-results`** i generuje raport jednym kliknięciem.  
✅ **Obsługuje TestNG, JUnit 4/5, Cucumber i inne frameworki** testowe.  
✅ **Pozwala przeglądać szczegóły testów** – błędy, logi, załączniki (np. screenshoty).

### 🔧 Jak zainstalować wtyczkę?
1️⃣ Otwórz **IDE** i przejdź do:
- `File → Settings → Plugins` (Windows/Linux)
- `IDE → Preferences → Plugins` (Mac)  
  2️⃣ Wyszukaj: **"Allure Report"** w zakładce **Marketplace**.  
  3️⃣ Kliknij **Install**, a potem **Restart IDE**.

### 📂 Jak używać wtyczki?
1️⃣ **Uruchom testy**, które zapisują wyniki do `allure-results`.  
2️⃣ W **dolnym panelu IDE** przejdź do zakładki **"Allure"**.  
3️⃣ Kliknij **"Generate Report"**, aby zobaczyć wyniki w IDE.  
4️⃣ Możesz nawigować po testach, sprawdzać błędy i załączniki.

### **📢 Zalety wtyczki Allure Report**
🚀 **Nie trzeba otwierać raportów w przeglądarce** – wszystko działa w IDE.  
🔍 **Szybki podgląd wyników testów** bez dodatkowych poleceń w terminalu.  
📊 **Wizualizacja błędów, logów i statystyk** testów.  
🛠️ **Łatwa integracja z popularnymi frameworkami** testowymi.

Jeśli pracujesz z Allure, ta wtyczka **znacznie ułatwia życie**! 🔥

## 🥒Gherkin

**Gherkin** jako plugin IDE służy do zapewnienia **wsparcia dla języka Gherkin**, używanego m.in. przez `pytest-bdd`.

Sam **Gherkin nie jest frameworkiem testowym**. Jest językiem służącym do opisywania scenariuszy zachowania aplikacji
w czytelnej, strukturalnej formie.

Przykład:

```gherkin
Feature: Login

  Scenario: Successful login
    Given the user is on the login page
    When the user enters valid credentials
    Then the dashboard should be displayed
```

Plugin pozwala IDE rozpoznawać taką składnię i odpowiednio ją obsługiwać.

### 1. Co daje plugin Gherkin?

W zależności od IDE/pluginu może zapewniać m.in.:

* rozpoznawanie plików `.feature`,
* kolorowanie składni Gherkin,
* podpowiedzi dla `Feature`, `Scenario`, `Given`, `When`, `Then` itd.,
* nawigację pomiędzy scenariuszem a implementacją kroku,
* sprawdzanie składni,
* wsparcie dla języka Gherkin podczas edycji.

Czyli zamiast traktować:

```text
login.feature
```

jak zwykły plik tekstowy, IDE rozumie, że jest to **plik zawierający scenariusze BDD**.

### 2. Gherkin a `pytest-bdd`

To bardzo ważne rozróżnienie:

```text
Gherkin
   ↓
język do opisywania zachowania

pytest-bdd
   ↓
framework/plugin umożliwiający wykonywanie
scenariuszy Gherkin jako testów pytest
```

Czyli Gherkin sam w sobie **nie wykonuje testów**.

Na przykład:

```gherkin
Given the user is on the login page
When the user enters valid credentials
Then the dashboard should be displayed
```

to tylko **opis scenariusza**.

Dopiero `pytest-bdd` łączy te kroki z Pythonem:

```python
@given("the user is on the login page")
def open_login_page(page):
    ...
```

### 3. Jak wygląda cały zestaw?

W Twoim przypadku można to przedstawić tak:

```text
Gherkin plugin
      ↓
obsługa plików .feature w IDE
      ↓
Gherkin
      ↓
opis scenariusza BDD
      ↓
pytest-bdd
      ↓
wykonanie scenariusza
      ↓
pytest
```

A jeżeli dodamy wcześniejsze elementy:

```text
Gherkin plugin
      ↓
.feature
      ↓
Gherkin
      ↓
pytest-bdd
      ↓
pytest
      ↓
pytest-playwright
      ↓
Playwright
      ↓
Browser
      ↓
allure-pytest-bdd
      ↓
Allure Report
```

### 4. Czy plugin Gherkin jest potrzebny do działania `pytest-bdd`?

**Nie.**

To istotne.

`pytest-bdd` może działać bez zainstalowanego pluginu Gherkin w IDE.

Plugin Gherkin jest przede wszystkim **narzędziem wspomagającym pracę programisty/testera w IDE**.

Czyli:

```text
pytest-bdd → potrzebny do wykonywania testów BDD
Gherkin plugin → ułatwia tworzenie i edycję plików .feature
```

Możesz więc mieć:

```text
pytest-bdd
pytest-playwright
allure-pytest-bdd
```

i testy będą działały nawet bez pluginu Gherkin.

### 5. Gherkin nie oznacza tylko `Given/When/Then`

Gherkin ma również inne elementy, np.:

```gherkin
Feature:
Background:
Scenario:
Scenario Outline:
Examples:
Given
When
Then
And
But
```

Przykładowo:

```gherkin
Feature: Board management

  Scenario: Create a new board
    Given the user is logged in
    When the user creates a board named "Test Board"
    Then the board should be created successfully
```

Plugin Gherkin pozwala IDE odpowiednio rozpoznawać te konstrukcje.

### Krótka definicja do notatek

> **Gherkin (plugin)** – plugin IDE zapewniający wsparcie dla języka Gherkin, używanego do tworzenia scenariuszy BDD
> w plikach `.feature`. Oferuje m.in. kolorowanie składni, walidację, podpowiedzi i nawigację po krokach
> `Given/When/Then`. Nie wykonuje testów – za wykonywanie scenariuszy Gherkin w Pythonie może odpowiadać np. `pytest-bdd`.

---

# 📚Dependencies — Opis

## 📕python-dotenv

**python-dotenv** to biblioteka Pythona służąca do **wczytywania zmiennych środowiskowych z pliku `.env`** do aplikacji.
Dzięki temu można przechowywać konfigurację (np. adresy API, tokeny, hasła, dane dostępowe) poza kodem źródłowym.

### Czym jest python-dotenv?

Zamiast wpisywać dane konfiguracyjne bezpośrednio w kodzie:

```python
API_URL = "https://api.test.com"
API_TOKEN = "secret-token"
```

możesz umieścić je w pliku `.env`:

```text
API_URL=https://api.test.com
API_TOKEN=secret-token
```

a następnie wczytać do aplikacji:

```python
from dotenv import load_dotenv
import os

load_dotenv()

api_url = os.getenv("API_URL")
api_token = os.getenv("API_TOKEN")
```

### Dlaczego jest używany?

Pozwala oddzielić:

* kod aplikacji,
* konfigurację środowiska.

Dzięki temu ten sam kod może działać na różnych środowiskach:

* DEV,
* TEST,
* QA,
* STAGE,
* PROD.

Wystarczy zmienić zawartość pliku `.env`.

### Instalacja

```bash
pip install python-dotenv
```

### Podstawowe użycie

#### Plik `.env`

```text
BASE_URL=https://api.test.com
USERNAME=test_user
PASSWORD=test_password
```

#### Kod

```python
from dotenv import load_dotenv
import os

load_dotenv()

base_url = os.getenv("BASE_URL")
username = os.getenv("USERNAME")
password = os.getenv("PASSWORD")
```

### Funkcja `load_dotenv()`

Najczęściej spotykana:

```python
load_dotenv()
```

Domyślnie szuka pliku `.env` w bieżącym katalogu projektu.

### Odczyt zmiennych

```python
import os

os.getenv("BASE_URL")
```

lub:

```python
os.environ["BASE_URL"]
```

Różnica:

```python
os.getenv("BASE_URL")
```

zwraca `None`, gdy zmienna nie istnieje.

Natomiast:

```python
os.environ["BASE_URL"]
```

wyrzuci:

```python
KeyError
```

### Wartości domyślne

```python
timeout = os.getenv(
    "TIMEOUT",
    "30"
)
```

Jeżeli zmienna nie istnieje:

```python
timeout == "30"
```

### Własny plik .env

Można wskazać konkretną lokalizację:

```python
from dotenv import load_dotenv

load_dotenv(".env.qa")
```

Przykład:

```text
.env.dev
.env.qa
.env.prod
```

### Typowy przykład w automatyzacji testów

Plik:

```text
BASE_URL=https://api.qa.company.com
TOKEN=abc123
```

Kod:

```python
from dotenv import load_dotenv
import os

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
TOKEN = os.getenv("TOKEN")
```

Test:

```python
response = requests.get(
    f"{BASE_URL}/users",
    headers={
        "Authorization": f"Bearer {TOKEN}"
    }
)
```

Dzięki temu nie trzeba zmieniać kodu przy przełączaniu środowisk.

### Integracja z pytest

Bardzo często spotykany wzorzec:

```python
# conftest.py

from dotenv import load_dotenv

load_dotenv()
```

Po uruchomieniu testów wszystkie zmienne są dostępne globalnie:

```python
import os

base_url = os.getenv("BASE_URL")
```

### Przykład z Pydantic

Często używany razem z Pydantic.

```python
from pydantic import BaseModel
import os

class Config(BaseModel):
    base_url: str
    token: str

config = Config(
    base_url=os.getenv("BASE_URL"),
    token=os.getenv("TOKEN")
)
```

Pydantic dodatkowo zweryfikuje poprawność konfiguracji.

### Typowe zastosowania w QA

#### 1. Adresy środowisk

```text
BASE_URL=https://qa.company.com
```

#### 2. Dane logowania

```text
USERNAME=test_user
PASSWORD=secret
```

#### 3. Tokeny API

```text
API_TOKEN=123456
```

#### 4. Parametry testów

```text
TIMEOUT=30
RETRY_COUNT=3
```

#### 5. Konfiguracja baz danych

```text
DB_HOST=localhost
DB_PORT=5432
DB_USER=test
DB_PASSWORD=password
```

### Dobre praktyki

#### Dodaj `.env` do `.gitignore`

Plik może zawierać:

* hasła,
* tokeny,
* klucze API.

Przykład:

```text
.env
.env.*
```

#### Udostępniaj `.env.example`

Przykład:

```text
BASE_URL=
USERNAME=
PASSWORD=
TOKEN=
```

Nowi członkowie zespołu wiedzą wtedy, jakie zmienne są wymagane.

#### Nie przechowuj sekretów w kodzie

Zamiast:

```python
TOKEN = "abc123"
```

lepiej:

```python
TOKEN = os.getenv("TOKEN")
```

### Zalety

* bardzo prosta konfiguracja,
* oddzielenie konfiguracji od kodu,
* łatwe przełączanie środowisk,
* bezpieczniejsze zarządzanie sekretami,
* świetna integracja z pytest i frameworkami webowymi.

### Ograniczenia

* samodzielnie nie szyfruje danych,
* plik `.env` nadal jest zwykłym plikiem tekstowym,
* w dużych organizacjach często zastępowany przez rozwiązania typu:

  * HashiCorp Vault,
  * AWS Secrets Manager,
  * Azure Key Vault.

### Krótka definicja do notatek

**python-dotenv** – biblioteka Pythona umożliwiająca wczytywanie zmiennych środowiskowych z pliku `.env`. Jest
wykorzystywana do przechowywania konfiguracji aplikacji i testów (adresów API, danych logowania, tokenów, parametrów
środowiskowych) poza kodem źródłowym, co ułatwia zarządzanie konfiguracją i zwiększa bezpieczeństwo.

## 📕pytest-playwright

**pytest-playwright** to oficjalna wtyczka integrująca bibliotekę Playwright z pytest. Udostępnia gotowe fixtures,
dzięki którym można wygodnie tworzyć i uruchamiać **automatyczne testy aplikacji webowych** w przeglądarkach.

Najprościej:

> **Playwright** odpowiada za automatyzację przeglądarki, a **pytest** za organizację i wykonywanie testów.

### Czym jest pytest-playwright?

Bez wtyczki można używać Playwright bezpośrednio:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()

    page = browser.new_page()
    page.goto("https://example.com")

    assert page.title() == "Example Domain"

    browser.close()
```

`pytest-playwright` upraszcza ten kod, ponieważ udostępnia gotowe fixtures, np. `page`:

```python
def test_homepage(page):
    page.goto("https://example.com")

    assert page.title() == "Example Domain"
```

Nie musisz samodzielnie:

* uruchamiać Playwright,
* tworzyć przeglądarki,
* tworzyć strony,
* zamykać przeglądarki.

W dużej mierze zajmuje się tym fixture dostarczony przez plugin.

### Instalacja

Instalacja:

```bash
pip install pytest-playwright
```

Następnie instalacja przeglądarek Playwright:

```bash
playwright install
```

Można też zainstalować konkretną przeglądarkę:

```bash
playwright install chromium
```

### Podstawowy test

```python
def test_login(page):

    page.goto("https://example.com/login")

    page.get_by_label("Username").fill("test_user")
    page.get_by_label("Password").fill("password")

    page.get_by_role("button", name="Login").click()

    assert page.get_by_text("Welcome").is_visible()
```

Tutaj:

* `page.goto()` – otwiera stronę,
* `get_by_label()` – znajduje pole formularza po etykiecie,
* `fill()` – wpisuje tekst,
* `get_by_role()` – znajduje element po roli dostępnościowej,
* `click()` – klika element,
* `is_visible()` – sprawdza widoczność.

### Najważniejsze fixtures

`pytest-playwright` dostarcza kilka istotnych fixtures.

#### `page`

Najczęściej używany.

Reprezentuje pojedynczą kartę/stronę w przeglądarce.

```python
def test_example(page):
    page.goto("https://example.com")
```

#### `browser`

Reprezentuje instancję przeglądarki.

```python
def test_example(browser):
    page = browser.new_page()

    page.goto("https://example.com")
```

#### `context`

Reprezentuje **Browser Context**, czyli izolowane środowisko przeglądarki.

```python
def test_example(context):
    page = context.new_page()

    page.goto("https://example.com")
```

Browser Context może mieć własne:

* cookies,
* local storage,
* session storage,
* ustawienia.

Jest to szczególnie przydatne przy izolowaniu testów.

#### `browser_type`

Pozwala pracować z typem przeglądarki:

```python
def test_example(browser_type):
    browser = browser_type.launch()
```

### Obsługiwane przeglądarki

Playwright obsługuje m.in.:

* Chromium,
* Firefox,
* WebKit.

Można więc uruchamiać ten sam test na różnych silnikach przeglądarek.

Przykładowo:

```bash
pytest --browser chromium
```

```bash
pytest --browser firefox
```

```bash
pytest --browser webkit
```

Można również uruchomić test na kilku przeglądarkach:

```bash
pytest --browser chromium --browser firefox
```

### Headless i headed

Domyślnie testy są uruchamiane **headless**, czyli bez widocznego okna przeglądarki.

```bash
pytest
```

Można uruchomić przeglądarkę z widocznym interfejsem:

```bash
pytest --headed
```

Jest to bardzo przydatne podczas debugowania.

---

### Tryb debugowania

Playwright pozwala również uruchomić test z narzędziami debugowania:

```bash
PWDEBUG=1 pytest
```

Na Windows PowerShell:

```powershell
$env:PWDEBUG=1
pytest
```

Można wtedy łatwiej obserwować wykonywanie testu.

### Automatyczne oczekiwanie

Jedną z ważnych cech Playwright jest **auto-waiting**.

Przykład:

```python
page.get_by_role(
    "button",
    name="Submit"
).click()
```

Playwright przed wykonaniem akcji automatycznie czeka, aż element będzie odpowiedni do interakcji.

Dzięki temu zwykle nie trzeba pisać:

```python
time.sleep(3)
```

i jest to jedna z istotnych różnic względem prostego podejścia opartego na ręcznym `sleep`.

### Locatory

Playwright udostępnia różne sposoby wyszukiwania elementów.

#### Role

```python
page.get_by_role(
    "button",
    name="Login"
)
```

#### Label

```python
page.get_by_label("Email")
```

#### Placeholder

```python
page.get_by_placeholder("Enter email")
```

#### Text

```python
page.get_by_text("Welcome")
```

#### Test ID

```python
page.get_by_test_id("login-button")
```

Można również używać CSS:

```python
page.locator("#login-button")
```

### Assertions

Playwright posiada również własny mechanizm asercji:

```python
from playwright.sync_api import expect

def test_title(page):

    page.goto("https://example.com")

    expect(page).to_have_title(
        "Example Domain"
    )
```

Można sprawdzać m.in.:

```python
expect(page.locator("h1")).to_be_visible()
```

```python
expect(page.locator("input")).to_have_value("Jan")
```

```python
expect(page.locator(".message")).to_contain_text("Success")
```

Asercje Playwright również posiadają mechanizm automatycznego oczekiwania.

### Screenshoty

Można wykonywać screenshoty:

```python
page.screenshot(
    path="screenshot.png"
)
```

Całej strony:

```python
page.screenshot(
    path="page.png",
    full_page=True
)
```

Jest to szczególnie przydatne przy debugowaniu nieudanych testów.

### Nagrywanie trace

Playwright posiada bardzo przydatną funkcję **Trace Viewer**.

Można rejestrować przebieg testu, a później analizować:

* wykonane akcje,
* screenshoty,
* DOM,
* requesty,
* response,
* czas wykonania poszczególnych operacji.

Jest to bardzo przydatne przy analizowaniu testów, które zawodzą tylko sporadycznie.

### Testy API

Playwright nie ogranicza się wyłącznie do UI. Udostępnia również klienta API.

Przykładowo:

```python
def test_api(api_request_context):

    response = api_request_context.get(
        "https://example.com/api/users"
    )

    assert response.ok
```

Dzięki temu można wykonywać zarówno testy UI, jak i API w ramach jednego ekosystemu Playwright.

### Integracja z pytest

To właśnie główna funkcja `pytest-playwright`.

Typowy test:

```python
def test_create_user(page):

    page.goto("/users")

    page.get_by_role(
        "button",
        name="Add user"
    ).click()

    page.get_by_label("Name").fill("Jan")

    page.get_by_role(
        "button",
        name="Save"
    ).click()

    expect(
        page.get_by_text("User created")
    ).to_be_visible()
```

`pytest` odpowiada za:

* wykrywanie testów,
* fixtures,
* parametryzację,
* markery,
* uruchamianie testów,
* raportowanie wyniku.

`pytest-playwright` dostarcza integrację z przeglądarką.

`Playwright` wykonuje operacje na stronie.

### Konfiguracja

Wtyczka udostępnia wiele opcji przez CLI.

Przykładowo:

```bash
pytest --browser chromium
```

```bash
pytest --headed
```

```bash
pytest --slowmo 500
```

`--slowmo` spowalnia wykonywanie operacji, co może być przydatne podczas debugowania.

Można też ustawić opcje globalnie za pomocą konfiguracji pytest, np. w `pytest.ini`.

### Typowe zastosowania w QA

`pytest-playwright` jest używany przede wszystkim do:

#### Testów UI

```text
otwarcie strony
      ↓
logowanie
      ↓
przejście do panelu
      ↓
utworzenie rekordu
      ↓
weryfikacja rezultatu
```

#### Testów E2E

Sprawdzanie całych procesów biznesowych z perspektywy użytkownika.

#### Testów regresyjnych

Automatyczne sprawdzanie, czy istniejące funkcjonalności nadal działają.

#### Cross-browser testing

Uruchamianie testów na Chromium, Firefox i WebKit.

#### Testów hybrydowych

Przygotowanie danych przez API → wykonanie operacji w UI → weryfikacja danych przez API.

To ostatnie podejście jest szczególnie interesujące w rozbudowanych frameworkach QA.

### pytest-playwright vs Selenium

W kontekście automatyzacji UI można spotkać oba rozwiązania:

|                            | pytest-playwright | Selenium                       |
|----------------------------|-------------------|--------------------------------|
| Język                      | Python + inne     | wiele języków                  |
| Automatyzacja przeglądarki | Playwright        | WebDriver                      |
| Auto-waiting               | ✅                | bardziej ręczne podejście      |
| Chromium                   | ✅                | ✅                             |
| Firefox                    | ✅                | ✅                             |
| WebKit                     | ✅                | pośrednio / inne podejścia     |
| API testing                | ✅                | nie jest głównym zastosowaniem |
| Integracja z pytest        | bardzo dobra      | przez odpowiednie biblioteki   |

Nie oznacza to, że jedno rozwiązanie automatycznie zastępuje drugie — oba są szeroko stosowane w automatyzacji testów.

### Zalety

* prosta integracja z pytest,
* gotowe fixtures,
* obsługa Chromium, Firefox i WebKit,
* automatyczne oczekiwanie na elementy,
* nowoczesne locatory,
* screenshoty i trace,
* możliwość testowania UI i API,
* dobre możliwości uruchamiania testów w CI/CD.

### Ograniczenia

* wymaga dodatkowych przeglądarek Playwright,
* testy UI są bardziej złożone i wolniejsze niż testy samego API,
* wymaga utrzymywania locatorów przy zmianach UI,
* podobnie jak inne frameworki UI, może wymagać dodatkowej pracy przy stabilizacji dużych zestawów testów.

### Krótka definicja do notatek

**pytest-playwright** – oficjalna wtyczka integrująca Playwright z pytest, udostępniająca gotowe fixtures
do automatyzacji przeglądarek i tworzenia testów UI/E2E. Umożliwia m.in. testowanie aplikacji na Chromium,
Firefox i WebKit, automatyczne oczekiwanie na elementy, wykonywanie screenshotów i trace'ów oraz integrację testów
UI z ekosystemem pytest.

---

## 📕pytest-bdd

pytest-bdd to rozszerzenie `pytest`, które pozwala tworzyć testy w podejściu **BDD (Behavior-Driven Development)**,
wykorzystując język **Gherkin**.

Najważniejsza idea: zamiast opisywać test wyłącznie kodem Pythona, definiujesz **zachowanie aplikacji w formie scenariusza biznesowego**, np.:

> Given użytkownik jest na stronie logowania
> When wpisze poprawne dane
> Then powinien zostać zalogowany

### 1. Instalacja

```bash
pip install pytest-bdd
```

Po instalacji `pytest-bdd` działa razem z `pytest`.

### 2. Gherkin – scenariusz `.feature`

Test BDD zwykle zaczyna się od pliku `.feature`.

Przykład:

```gherkin
Feature: Login

  Scenario: Successful login
    Given the user is on the login page
    When the user enters valid credentials
    And clicks the login button
    Then the user should be logged in
```

Tutaj mamy klasyczną strukturę:

* **Feature** – funkcjonalność, którą testujemy
* **Scenario** – konkretny przypadek testowy
* **Given** – stan początkowy / przygotowanie
* **When** – wykonywana akcja
* **Then** – oczekiwany rezultat
* **And** – kontynuacja poprzedniego kroku

To właśnie język **Gherkin**.

### 3. Połączenie z Pythonem

Sam `.feature` opisuje **co** ma się wydarzyć, ale nie mówi jeszcze **jak** to zrobić.

W Pythonie definiujemy implementację poszczególnych kroków.

Przykładowo:

```python
from pytest_bdd import given, when, then


@given("the user is on the login page")
def open_login_page(page):
    page.goto("https://example.com/login")


@when("the user enters valid credentials")
def enter_credentials(page):
    page.get_by_label("Username").fill("user")
    page.get_by_label("Password").fill("password")


@when("clicks the login button")
def click_login(page):
    page.get_by_role("button", name="Login").click()


@then("the user should be logged in")
def verify_login(page):
    assert page.get_by_text("Welcome").is_visible()
```

Czyli:

**Gherkin:**

```text
Given the user is on the login page
```

jest połączony z:

```python
@given("the user is on the login page")
```

a kod wewnątrz funkcji wykonuje rzeczywistą akcję.

### 4. `pytest-bdd` + `pytest`

To ważne: `pytest-bdd` **nie jest alternatywą dla pytest**.

Jest rozszerzeniem pytest.

Można to przedstawić tak:

```text
pytest
  │
  └── pytest-bdd
        │
        ├── Gherkin / .feature
        ├── Given
        ├── When
        └── Then
```

Dzięki temu nadal korzystasz z mechanizmów pytest, takich jak:

* fixtures,
* parametrization,
* assertions,
* markers,
* plugins,
* CLI,
* raportowanie.

### 5. `pytest-bdd` + Playwright

W Twoim przypadku jest to szczególnie ciekawe, ponieważ używasz `pytest-playwright`.

Możesz połączyć:

```text
pytest-bdd
     ↓
pytest
     ↓
pytest-playwright
     ↓
Playwright
     ↓
Browser
```

Na przykład:

#### `login.feature`

```gherkin
Feature: Login

  Scenario: Successful login
    Given the user is on the login page
    When the user logs in with valid credentials
    Then the dashboard should be displayed
```

#### Python

```python
from pytest_bdd import given, when, then


@given("the user is on the login page")
def open_login_page(page):
    page.goto("https://example.com/login")


@when("the user logs in with valid credentials")
def login(page):
    page.get_by_label("Username").fill("user")
    page.get_by_label("Password").fill("password")
    page.get_by_role("button", name="Login").click()


@then("the dashboard should be displayed")
def verify_dashboard(page):
    assert page.get_by_role("heading", name="Dashboard").is_visible()
```

Tutaj:

* `pytest-bdd` odpowiada za BDD/Gherkin,
* `pytest-playwright` dostarcza fixture `page`,
* Playwright steruje przeglądarką,
* pytest uruchamia cały test.

### 6. Fixtures

`pytest-bdd` bardzo dobrze współpracuje z fixtures z pytest.

Na przykład:

```python
@pytest.fixture
def user():
    return {
        "username": "test_user",
        "password": "secret"
    }
```

Możesz później wykorzystać ją w step definition:

```python
@given("the user has valid credentials")
def valid_credentials(user):
    assert user["username"]
    assert user["password"]
```

W praktyce oznacza to, że możesz wykorzystać całą architekturę fixture, którą znasz z normalnego pytest.

### 7. Parametryzacja scenariuszy

BDD pozwala również tworzyć scenariusze z różnymi danymi.

Przykład:

```gherkin
Scenario Outline: Login with different credentials
    Given the user is on the login page
    When the user enters "<username>" and "<password>"
    Then the login result should be "<result>"

Examples:
    | username | password | result  |
    | user1    | pass1    | success |
    | user2    | wrong    | failure |
```

Dzięki temu jeden scenariusz może zostać wykonany wielokrotnie z różnymi danymi.

To jest odpowiednik podejścia parametryzowanego, które znasz z `pytest.mark.parametrize`.

### 8. Po co właściwie używać `pytest-bdd`?

Główną zaletą jest **czytelność testów dla osób nietechnicznych**.

Normalny test:

```python
def test_successful_login(page):
    page.goto("/login")
    page.get_by_label("Username").fill("user")
    page.get_by_label("Password").fill("password")
    page.get_by_role("button", name="Login").click()

    assert page.get_by_text("Dashboard").is_visible()
```

Test BDD:

```gherkin
Scenario: Successful login
    Given the user is on the login page
    When the user logs in with valid credentials
    Then the dashboard should be displayed
```

Drugi zapis jest znacznie bardziej **biznesowy**.

Dlatego BDD może być przydatne, gdy w projekcie współpracują ze sobą np.:

* QA,
* developerzy,
* Product Owner,
* analitycy biznesowi,
* osoby biznesowe.

Scenariusz `.feature` może być zrozumiały nawet dla osoby, która nie zna Pythona.

### 9. Czy każdy projekt powinien używać `pytest-bdd`?

Nie.

BDD ma sens przede wszystkim wtedy, gdy **czytelne scenariusze biznesowe są rzeczywiście potrzebne**.

Jeżeli jesteś jedyną osobą piszącą testy automatyczne i testy mają przede wszystkim techniczny charakter, klasyczny pytest może być prostszy:

```python
def test_create_board():
    ...
```

Zamiast:

```text
Scenario: Create a new board
    Given ...
    When ...
    Then ...
```

`pytest-bdd` dodaje dodatkową warstwę abstrakcji, więc w prostych projektach może być niepotrzebne.

### 10. `pytest-bdd` a Cucumber

Jeżeli spotkasz **Cucumber**, warto wiedzieć, że idea jest bardzo podobna.

Oba wykorzystują:

**Gherkin → Given / When / Then → step definitions**

Różnica jest przede wszystkim w ekosystemie.

W Pythonie możesz używać:

```text
pytest + pytest-bdd
```

podczas gdy w innych językach popularne są rozwiązania oparte o Cucumber.

### 11. Jak wygląda cały przepływ?

W typowym projekcie:

```text
login.feature
      │
      │ Gherkin
      ↓
pytest-bdd
      │
      │ mapowanie kroków
      ↓
Python step definitions
      │
      ├── pytest fixtures
      │
      ├── Playwright
      ├── Requests
      └── inne biblioteki
      │
      ↓
   pytest
      │
      ↓
  test result
      │
      ↓
Allure
```

Czyli `pytest-bdd` jest przede wszystkim **warstwą BDD nad pytest**, a nie biblioteką do samego wykonywania testów.

### Krótka definicja do notatek

> **pytest-bdd** – rozszerzenie `pytest` umożliwiające tworzenie testów w podejściu BDD z wykorzystaniem języka Gherkin
> (`Feature`, `Scenario`, `Given`, `When`, `Then`). Łączy biznesowo opisane scenariusze `.feature` z implementacją
> kroków w Pythonie i współpracuje z fixtures oraz innymi pluginami pytest, np. `pytest-playwright`.

---

## 📕playwright install

Playwright `playwright install` **nie jest biblioteką ani pluginem Pythona**. Jest to **polecenie CLI Playwright**,
które służy do pobrania i zainstalowania przeglądarek, którymi Playwright będzie sterował podczas testów.

To ważne rozróżnienie, ponieważ w Twoim projekcie masz np.:

```bash
pip install pytest-playwright
```

ale to **nie instaluje jeszcze przeglądarek**.

Dlatego wykonuje się:

```bash
playwright install
```

### 1. Co robi `playwright install`?

Polecenie pobiera przeglądarki wymagane przez Playwright:

* **Chromium**
* **Firefox**
* **WebKit**

Czyli:

```text
pytest-playwright
        ↓
instaluje integrację pytest ↔ Playwright

playwright install
        ↓
instaluje przeglądarki
        ↓
Chromium / Firefox / WebKit
```

Bez zainstalowanych browser binaries test Playwright może zakończyć się błędem informującym, że dana przeglądarka nie została zainstalowana.

### 2. Instalacja wszystkich przeglądarek

Najprościej:

```bash
playwright install
```

Instaluje to wszystkie przeglądarki obsługiwane przez Playwright.

### 3. Instalacja konkretnej przeglądarki

Możesz również zainstalować tylko wybraną:

```bash
playwright install chromium
```

albo:

```bash
playwright install firefox
```

lub:

```bash
playwright install webkit
```

Przykładowo, jeżeli Twoje testy wykorzystują wyłącznie Chromium:

```bash
pip install pytest-playwright
playwright install chromium
```

nie musisz pobierać pozostałych przeglądarek.

### 4. Dlaczego Playwright sam nie korzysta z przeglądarki zainstalowanej w Windows?

To jedna z ważniejszych rzeczy.

Playwright korzysta z **własnych, kompatybilnych wersji przeglądarek**, które pobiera za pomocą `playwright install`.

Czyli nie chodzi po prostu o:

```text
Google Chrome zainstalowany w Windows
```

ale o wersję Chromium zarządzaną przez Playwright.

Dzięki temu Playwright ma większą kontrolę nad zgodnością wersji frameworka i przeglądarki.

### 5. Jak to wygląda w Twoim projekcie?

Jeżeli masz:

```bash
pip install pytest-playwright
```

to typowa konfiguracja wygląda:

```bash
pip install pytest
pip install pytest-playwright
playwright install
```

A potem możesz napisać:

```python
def test_homepage(page):
    page.goto("https://example.com")

    assert page.title() == "Example Domain"
```

`page` pochodzi z `pytest-playwright`, a sam browser jest dostarczany przez instalację Playwright.

### 6. `playwright install` vs `pip install playwright`

To również warto rozróżnić:

| Polecenie                       | Co robi                                     |
| ------------------------------- | ------------------------------------------- |
| `pip install playwright`        | instaluje bibliotekę Playwright dla Pythona |
| `pip install pytest-playwright` | instaluje integrację Playwright z pytest    |
| `playwright install`            | pobiera przeglądarki Playwright             |
| `playwright install chromium`   | pobiera tylko Chromium                      |

W Twoim przypadku najczęściej wystarczy:

```bash
pip install pytest-playwright
playwright install
```

ponieważ `pytest-playwright` ma Playwright jako zależność.

### 7. Czy `playwright install` powinien być w `requirements.txt`?

Nie.

To **polecenie CLI**, a nie dependency do wpisania jako:

```text
playwright install
```

w `requirements.txt`.

W `requirements.txt` możesz mieć np.:

```text
pytest
pytest-playwright
```

a po instalacji zależności wykonujesz:

```bash
playwright install
```

W CI/CD często wygląda to więc mniej więcej tak:

```bash
pip install -r requirements.txt
playwright install
pytest
```

### Krótka definicja do notatek

> **`playwright install`** – polecenie CLI Playwright służące do pobrania i instalacji przeglądarek używanych przez
> Playwright (`Chromium`, `Firefox`, `WebKit`). Nie jest biblioteką ani pluginem, lecz krokiem konfiguracji środowiska
> potrzebnym do wykonywania testów Playwright.

---

## 📕Faker

**Faker** to biblioteka Pythona służąca do **generowania realistycznych danych testowych**. Pozwala automatycznie
tworzyć losowe imiona, nazwiska, adresy, numery telefonów, adresy e-mail, daty, numery kart płatniczych, nazwy firm
i wiele innych typów danych.

Jest bardzo popularna w testach automatycznych, seedowaniu baz danych oraz tworzeniu danych testowych do API.

### Czym jest Faker?

Zamiast ręcznie tworzyć dane:

```python
user = {
    "name": "Jan Kowalski",
    "email": "jan.kowalski@test.pl"
}
```

możesz generować je automatycznie:

```python
from faker import Faker

fake = Faker()

user = {
    "name": fake.name(),
    "email": fake.email()
}
```

Przy każdym uruchomieniu otrzymasz nowe, realistyczne dane.

### Instalacja

```bash
pip install faker
```

### Podstawowe użycie

```python
from faker import Faker

fake = Faker()

print(fake.name())
print(fake.email())
print(fake.phone_number())
```

Przykładowy wynik:

```text
Anna Nowak
anna.nowak@example.org
+48 601 123 456
```

### Najczęściej używane generatory

#### Osoby

```python
fake.first_name()
fake.last_name()
fake.name()
```

Przykład:

```text
Jan
Kowalski
Jan Kowalski
```

#### E-mail

```python
fake.email()
fake.company_email()
```

Przykład:

```text
jan.nowak@example.com
```

#### Adres

```python
fake.street_address()
fake.city()
fake.postcode()
fake.address()
```

Przykład:

```text
ul. Lipowa 15
Gdańsk
80-001
```

#### Firma

```python
fake.company()
fake.job()
```

Przykład:

```text
ABC Solutions Sp. z o.o.
QA Engineer
```

#### Internet

```python
fake.user_name()
fake.password()
fake.url()
fake.domain_name()
```

#### Daty

```python
fake.date()
fake.date_of_birth()
fake.future_date()
fake.past_date()
```

#### Liczby

```python
fake.random_int()
fake.pyfloat()
```

### Lokalizacja (locale)

Faker obsługuje wiele języków i krajów.

Polskie dane:

```python
from faker import Faker

fake = Faker("pl_PL")
```

Przykład:

```python
print(fake.name())
print(fake.address())
```

Wynik:

```text
Michał Wiśniewski

ul. Długa 5
80-200 Gdańsk
```

Inne locale:

```python
Faker("en_US")
Faker("de_DE")
Faker("fr_FR")
```

### Powtarzalne dane (seed)

Jeżeli chcesz generować zawsze te same dane:

```python
from faker import Faker

Faker.seed(123)

fake = Faker()

print(fake.name())
```

Przy każdym uruchomieniu wynik będzie identyczny.

Przydatne w testach regresyjnych.

### Generowanie wielu rekordów

```python
for _ in range(5):
    print(
        fake.name(),
        fake.email()
    )
```

Przykład:

```text
Jan Kowalski jan@test.pl
Anna Nowak anna@test.pl
Piotr Zieliński piotr@test.pl
...
```

### Integracja z pytest

Bardzo częsty scenariusz:

```python
from faker import Faker

fake = Faker()

def test_create_user():

    payload = {
        "name": fake.name(),
        "email": fake.email()
    }

    response = client.post(
        "/users",
        json=payload
    )

    assert response.status_code == 201
```

Dzięki temu każdy test używa nowych danych.

### Fixtures w pytest

```python
import pytest
from faker import Faker

@pytest.fixture
def fake():
    return Faker()
```

Użycie:

```python
def test_user(fake):

    email = fake.email()

    assert "@" in email
```

### Typowe zastosowania w QA

#### 1. Tworzenie użytkowników testowych

```python
payload = {
    "name": fake.name(),
    "email": fake.email()
}
```

#### 2. Testowanie walidacji formularzy

```python
fake.email()
fake.phone_number()
fake.postcode()
```

#### 3. Przygotowanie danych do API

```python
response = requests.post(
    "/users",
    json={
        "name": fake.name(),
        "email": fake.email()
    }
)
```

#### 4. Seedowanie bazy danych

```python
for _ in range(1000):
    create_user(
        name=fake.name(),
        email=fake.email()
    )
```

#### 5. Testy obciążeniowe

Generowanie dużej liczby unikalnych rekordów:

```python
fake.uuid4()
fake.email()
fake.user_name()
```

### Zalety

* bardzo szybkie generowanie danych,
* setki gotowych typów danych,
* obsługa wielu krajów i języków,
* łatwa integracja z pytest,
* możliwość generowania realistycznych danych,
* możliwość uzyskania powtarzalnych wyników przez seed.

### Ograniczenia

* dane są realistyczne, ale fikcyjne,
* wygenerowane wartości nie zawsze spełniają wymagania konkretnego systemu,
* czasami trzeba tworzyć własne generatory dla niestandardowych formatów danych.

### Krótka definicja do notatek

**Faker** – biblioteka Pythona służąca do generowania losowych, realistycznych danych testowych, takich jak imiona,
nazwiska, adresy, e-maile, numery telefonów, daty czy dane firmowe. Jest powszechnie wykorzystywana w automatyzacji
testów, przygotowywaniu danych testowych oraz seedowaniu baz danych.

---

## 📕pytest-playwright-visual-snapshot

`pytest-playwright-visual-snapshot` to plugin dla `pytest`, który umożliwia wykonywanie **testów wizualnych
(Visual Regression Testing)** z wykorzystaniem Playwright.

Jego głównym zadaniem jest porównywanie aktualnego wyglądu strony internetowej z wcześniej zapisanym zrzutem ekranu (*snapshotem*).

Dzięki temu możesz wykryć zmiany wizualne, które niekoniecznie powodują błędy funkcjonalne, np.:

- przesunięcie przycisku,
- zmianę rozmiaru elementu,
- zniknięcie obrazka,
- zmianę koloru tła,
- nieprawidłowe rozmieszczenie komponentów,
- zmianę wyglądu całej strony.

To właśnie **Visual Regression Testing** – testowanie regresji wizualnej.

### 1. Instalacja

Instalujesz plugin za pomocą:

```
pip install pytest-playwright-visual-snapshot
```

Plugin wymaga Pythona w wersji 3.11 lub nowszej. Automatycznie korzysta z `pytest-playwright`, a także z bibliotek
odpowiedzialnych za przetwarzanie i porównywanie obrazów.

Jeżeli nie masz jeszcze zainstalowanej przeglądarki:

```
playwright install chromium
```

### 2. Jak działa Visual Regression Testing?

Załóżmy, że testujesz stronę logowania.

Pierwsze uruchomienie testu zapisuje wygląd strony jako wzorcowy obraz.

Przy kolejnym uruchomieniu plugin wykonuje następny screenshot i porównuje go z zapisanym wzorcem.

**Przykład porównania**

Expected  
Wzorcowy screenshot

Actual  
Aktualny screenshot

**Visual mismatch** – wykryto różnice w wyglądzie.

Jeśli wygląd jest zgodny z ustalonym poziomem tolerancji, test przechodzi. Jeżeli różnice przekraczają tolerancję, test
kończy się niepowodzeniem.

### 3. Podstawowe użycie

Plugin udostępnia fixture `assert_snapshot`, która odpowiada za wykonanie screenshotu i porównanie go z zapisanym wzorcem.

Przykład:

```python
def test_homepage(page, assert_snapshot):
    page.goto("https://example.com")

    assert_snapshot(page)
```

W tym przykładzie:

1. Playwright otwiera stronę.
2. `assert_snapshot(page)` wykonuje screenshot.
3. Jeżeli nie istnieje jeszcze wzorzec, zostaje utworzony.
4. Przy kolejnych uruchomieniach aktualny screenshot jest porównywany z zapisanym.

Nie musisz samodzielnie implementować mechanizmu porównywania obrazów.

### 4. Pierwsze uruchomienie i aktualizacja snapshotów

To jeden z ważniejszych aspektów działania pluginu.

**Pierwsze uruchomienie:**

```
pytest
```

Plugin tworzy wzorcowe screenshoty, ale test kończy się niepowodzeniem z komunikatem informującym o utworzeniu nowych snapshotów.

To celowe zachowanie – tester powinien najpierw sprawdzić, czy zapisany obraz rzeczywiście przedstawia oczekiwany wygląd aplikacji.

**Kolejne uruchomienia:**

```
pytest
```

Plugin porównuje aktualne screenshoty z zapisanymi wzorcami.

**Aktualizacja snapshotów:**

```
pytest --update-snapshots
```

Pozwala zaktualizować wzorcowe obrazy. Test również kończy się niepowodzeniem, aby wymusić ręczną weryfikację zmian.

To zabezpieczenie przed przypadkowym zaakceptowaniem niepożądanych zmian wizualnych.

### 5. Co się dzieje, gdy plugin wykryje różnice?

W przypadku niezgodności tworzony jest katalog `snapshot_tests_failures`, zawierający trzy obrazy:

| Plik           | Znaczenie                             |
| -------------- | ------------------------------------- |
| `expected_...` | zapisany wzorcowy screenshot          |
| `actual_...`   | aktualny screenshot                   |
| `diff_...`     | obraz przedstawiający wykryte różnice |

Dzięki temu możesz szybko zobaczyć, co dokładnie zmieniło się na stronie.

### 6. Tolerancja porównywania

Nie zawsze dwa screenshoty będą identyczne piksel po pikselu.

Mogą wystąpić niewielkie różnice wynikające np. z renderowania tekstu czy antyaliasingu.

Plugin udostępnia parametr `threshold`, który określa tolerancję porównania w zakresie od `0` do `1`. Domyślna wartość to `0.1`.

Możesz również użyć `fail_fast`, aby test zakończył się już po wykryciu pierwszego różniącego się piksela.

Przykładowo:

```python
def test_homepage(page, assert_snapshot):
    page.goto("https://example.com")

    assert_snapshot(
        page,
        threshold=0.05,
        fail_fast=True
    )
```

Niższa tolerancja oznacza bardziej rygorystyczne porównywanie.

### 7. Maskowanie dynamicznych elementów

Wyobraź sobie, że testujesz stronę zawierającą:

- aktualną datę i godzinę,
- awatar użytkownika,
- dynamiczne reklamy,
- zmieniające się informacje o liczbie produktów.

Takie elementy mogą powodować niepotrzebne błędy porównania, nawet jeśli właściwy wygląd aplikacji się nie zmienił.

Plugin pozwala je zamaskować.

```python
def test_homepage(page, assert_snapshot):
    page.goto("https://example.com")

    assert_snapshot(
        page,
        mask_elements=[
            ".timestamp",
            ".user-avatar",
            "#dynamic-content"
        ]
    )
```

Podane elementy zostaną zamaskowane podczas wykonywania screenshotu i nie będą wpływały na porównanie w zwykły sposób.

Można też skonfigurować globalne maski w `pytest.ini`.

### 8. Przydatne opcje CLI

| Opcja                        | Działanie                                                                                |
| ---------------------------- | ---------------------------------------------------------------------------------------- |
| `--update-snapshots`         | aktualizuje wzorcowe screenshoty                                                         |
| `--ignore-size-diff`         | pozwala wygenerować obrazy porównawcze również wtedy, gdy screenshoty mają różne wymiary |
| `--disable-visual-snapshots` | wyłącza porównywanie snapshotów                                                          |

Przykład:

```
pytest --disable-visual-snapshots
```

Może być przydatne np. podczas lokalnego uruchamiania testów, kiedy nie potrzebujesz kontroli wizualnej.

### `pytest-playwright-visual-snapshot` a `pytest-playwright`

To dwie różne rzeczy:

| Plugin                              | Zastosowanie                                               |
| ----------------------------------- | ---------------------------------------------------------- |
| `pytest-playwright`                 | automatyzacja przeglądarki i testy UI                      |
| `pytest-playwright-visual-snapshot` | porównywanie screenshotów i wykrywanie regresji wizualnych |

Możesz używać ich razem.

Przykładowa architektura:

```
pytest
  │
  ├── pytest-playwright
  │      └── Playwright
  │             └── Browser
  │
  └── pytest-playwright-visual-snapshot
         └── Screenshot comparison
                ├── Expected
                ├── Actual
                └── Diff
```

### 10. Kiedy warto go używać?

W Twoim projekcie testującym Automation Test Store mógłbyś wykorzystać go np. do:

- sprawdzania wyglądu strony głównej,
- kontroli wyglądu strony logowania,
- sprawdzania układu kategorii produktów,
- wykrywania zmian w wyglądzie kart produktów,
- kontroli wyglądu koszyka.

Ważne: testy wizualne nie zastępują zwykłych asercji funkcjonalnych. Przykładowo screenshot nie potwierdzi, że przycisk
logowania rzeczywiście loguje użytkownika.

### Krótka definicja do notatek

> **pytest-playwright-visual-snapshot** – plugin pytest integrujący Playwright z testowaniem regresji wizualnej
> (Visual Regression Testing). Udostępnia fixture `assert_snapshot`, która wykonuje screenshoty i porównuje
> je z zapisanymi wzorcami, wykrywając niepożądane zmiany w wyglądzie aplikacji. Obsługuje tolerancję porównania,
> maskowanie dynamicznych elementów oraz generowanie obrazów `expected`, `actual` i `diff`.

---

## 📕allure-pytest-bdd

Allure Report `allure-pytest-bdd` to plugin integrujący **Allure Report** z **pytest-bdd**.

Jego zadaniem jest sprawienie, żeby testy napisane w BDD za pomocą `pytest-bdd` były odpowiednio zbierane i prezentowane w raporcie Allure.

Czyli:

```text
pytest-bdd
    ↓
testy BDD / Gherkin
    ↓
allure-pytest-bdd
    ↓
Allure
    ↓
raport testów
```

### 1. Po co jest `allure-pytest-bdd`?

Sam `pytest-bdd` pozwala uruchamiać scenariusze:

```gherkin
Scenario: Successful login
    Given the user is on the login page
    When the user logs in
    Then the dashboard is displayed
```

Natomiast `allure-pytest-bdd` pozwala przekazać informacje o wykonaniu tych scenariuszy do Allure, dzięki czemu raport może przedstawiać strukturę BDD w czytelnej formie.

Możesz więc zobaczyć m.in.:

* `Feature`
* `Scenario`
* kroki `Given / When / Then`
* status testu
* czas wykonania
* błędy i stack trace
* załączniki
* screenshoty
* informacje o środowisku

### 2. Instalacja

Instalujesz plugin przez:

```bash
pip install allure-pytest-bdd
```

Ważne: **nie instalujemy jednocześnie `allure-pytest` i `allure-pytest-bdd`**. To dwa osobne, konkurujące pluginy,
które rejestrują tę samą opcję `--alluredir`. Przy próbie użycia obu `pytest` kończy się błędem:

```text
ValueError: option names {'--alluredir'} already added
```

Role są takie:

```text
allure-pytest
      ↓
zwykłe testy pytest (bez BDD)

allure-pytest-bdd
      ↓
testy pytest-bdd (wystarcza samo to, bez allure-pytest)
```

### 3. Przykład

Masz scenariusz:

```gherkin
Feature: Login

  Scenario: Successful login
    Given the user is on the login page
    When the user enters valid credentials
    Then the dashboard should be displayed
```

oraz implementację:

```python
from pytest_bdd import given, when, then


@given("the user is on the login page")
def open_login_page(page):
    page.goto("https://example.com/login")


@when("the user enters valid credentials")
def enter_credentials(page):
    page.get_by_label("Username").fill("user")
    page.get_by_label("Password").fill("password")


@then("the dashboard should be displayed")
def verify_dashboard(page):
    assert page.get_by_role("heading", name="Dashboard").is_visible()
```

Uruchamiasz:

```bash
pytest --alluredir=allure-results
```

(W tym projekcie opcja `--alluredir` jest już wpisana w `pytest.ini`, więc wystarczy samo `pytest`. Patrz punkt 7.)

Po wykonaniu testów powstają dane dla Allure w katalogu:

```text
allure-results/
```

Następnie możesz wygenerować raport:

```bash
allure serve allure-results
```

### 4. Co daje to w raporcie?

Zamiast widzieć wyłącznie techniczną nazwę funkcji Pythona:

```text
test_login.py::test_successful_login
```

raport może prezentować test w kontekście BDD:

```text
Feature: Login

  Scenario: Successful login
      Given the user is on the login page
      When the user enters valid credentials
      Then the dashboard should be displayed
```

To jest szczególnie przydatne w projektach, gdzie scenariusze BDD mają być czytelne również dla osób nietechnicznych.

### 5. `allure-pytest-bdd` a `allure-pytest`, `Allure CLI`

Warto zapamiętać różnicę:

| Plugin              | Do czego służy                                                                                |
|---------------------|-----------------------------------------------------------------------------------------------|
| `allure-pytest`     | integruje Allure ze zwykłym pytest (bez BDD), **nie instalować razem z `allure-pytest-bdd`**  |
| `allure-pytest-bdd` | integruje Allure z pytest-bdd                                                                 |
| `pytest-bdd`        | umożliwia pisanie testów BDD/Gherkin                                                          |
| `Allure CLI`        | generuje i prezentuje raport HTML na podstawie `allure-results` (osobny program, wymaga Javy) |

Czyli `allure-pytest-bdd` jest **warstwą integracyjną**, a nie osobnym frameworkiem testowym.

### 6. W Twoim stacku

Jeżeli używasz jednocześnie:

* `pytest`
* `pytest-bdd`
* `pytest-playwright`
* `allure-pytest-bdd`

to całość może wyglądać tak:

```text
                    pytest
                      │
          ┌───────────┴───────────┐
          ↓                       ↓
     pytest-bdd             pytest-playwright
          │                       │
          ↓                       ↓
     Gherkin/BDD              Playwright
          │                       │
          └───────────┬───────────┘
                      ↓
                   Testy
                      │
                      ↓
             allure-pytest-bdd
                      │
                      ↓
                 Allure Report
```

A w przypadku Twojego projektu automatyzacji UI mogłoby to oznaczać:

```text
.feature
   ↓
pytest-bdd
   ↓
Python step definitions
   ↓
pytest-playwright
   ↓
Playwright
   ↓
Browser
   ↓
allure-pytest-bdd
   ↓
Allure Report
```

### 7. Konfiguracja w tym projekcie

#### `requirements.txt`

```text
allure-pytest-bdd
allure-python-commons
attrs
```

`allure-python-commons` i `attrs` instalują się automatycznie razem z pluginem. Trafiają do `requirements.txt` po
`pip freeze`, więc nie dopisujemy ich ręcznie, o ile używamy `pip freeze`.

#### `pytest.ini` (`addopts`)

```ini
addopts = --gherkin-terminal-reporter -vv
    --alluredir=allure-results --clean-alluredir
    --tracing retain-on-failure --video retain-on-failure --screenshot only-on-failure
```

| Opcja                          | Działanie                                                                              |
|--------------------------------|----------------------------------------------------------------------------------------|
| `--alluredir=allure-results`   | katalog, do którego plugin zapisuje wyniki                                             |
| `--clean-alluredir`            | czyści ten katalog przy każdym uruchomieniu, więc nie mieszają się stare i nowe wyniki |
| `--tracing retain-on-failure`  | plik `trace.zip` tylko dla testów, które się nie powiodły                              |
| `--video retain-on-failure`    | nagranie `.webm` tylko dla testów, które się nie powiodły                              |
| `--screenshot only-on-failure` | zrzut ekranu `.png` tylko dla testów, które się nie powiodły                           |

Kolejne linie `addopts` muszą być wcięte (4 spacje), inaczej `pytest` ich nie dołączy.

#### `.gitignore`

```text
allure-results
allure-report
test-results
```

#### `tests/conftest.py` (sekcja `ALLURE REPORT`)

Hooki w `conftest.py` robią trzy rzeczy:

1. **Czyszczenie starego raportu** – `pytest_sessionstart` usuwa katalog `allure-report` na starcie każdego uruchomienia
2. **Załączniki** – `pytest_runtest_setup` zapamiętuje pliki istniejące przed testem, a `pytest_runtest_teardown`
   dołącza do raportu **nowe** pliki z `test-results` i `snapshot_failures` (`.png`, `.webm`, `.zip`).
   Robimy to po teardownie, bo Playwright zapisuje trace, wideo i screenshot dopiero przy zamykaniu kontekstu
3. **Generowanie raportu** – `pytest_terminal_summary` zapisuje `environment.properties` i, jeżeli **Allure CLI**
   jest w `PATH`, wywołuje `allure generate`. Bez Allure CLI wypisuje podpowiedź, co zrobić

#### Co czyści się przy każdym uruchomieniu

| Katalog              | Kto czyści                                          |
|----------------------|-----------------------------------------------------|
| `allure-results`     | Allure (`--clean-alluredir`)                        |
| `allure-report`      | hook `pytest_sessionstart` w `conftest.py`          |
| `test-results`       | `pytest-playwright`                                 |
| `snapshot_failures`  | `pytest-playwright-visual-snapshot`                 |

### 8. Jak wygląda cały przepływ w projekcie

```text
pytest
   ↓
allure-pytest-bdd zapisuje wyniki → allure-results/
   ↓
hooki w conftest.py dołączają screenshoty, wideo, trace i obrazy z testów wizualnych
   ↓
Allure CLI (allure generate) → allure-report/
   ↓
allure open allure-report
```

Załączniki pojawiają się **tylko przy testach, które się nie powiodły**. Dla testów wizualnych w raporcie są obrazy
`actual`, `expected` i `diff`. Plik `trace.zip` można pobrać z raportu i otworzyć poleceniem:

```bash
playwright show-trace trace.zip
```

albo na stronie https://trace.playwright.dev

#### Jak sprawdzić, że załączniki działają (test wizualny)

1. Uszkadzamy jeden wzorzec, zamalowując jego część, np. dla `tests/steps/visual/test_product_tags_visual.py`
   (obraz musi zachować ten sam rozmiar)
2. Uruchamiamy tylko ten scenariusz: `pytest tests/steps/visual/test_product_tags_visual.py -k tags_tab_looks`
3. W raporcie sprawdzamy załączniki `actual`, `expected`, `diff`
4. Przywracamy wzorzec: `git checkout -- tests/snapshots/test_product_tags_visual/test_the_tags_tab_looks_as_expected`

### Krótka definicja do notatek

> **allure-pytest-bdd** – plugin integrujący Allure Report z `pytest-bdd`, umożliwiający raportowanie testów BDD/Gherkin
> w Allure, wraz ze scenariuszami, krokami `Given/When/Then`, statusami, błędami i załącznikami.

---

## 📕Allure CLI

**Allure CLI** to osobny program (nie biblioteka Pythona), który zamienia surowe wyniki testów z katalogu
`allure-results` na gotowy **raport HTML**.

To ważne rozróżnienie:

```text
allure-pytest-bdd
      ↓
zapisuje wyniki (pliki JSON i załączniki) do allure-results/

Allure CLI
      ↓
generuje z nich raport HTML (allure-report/)
```

Bez Allure CLI testy nadal się wykonują i `allure-results` się zapisuje, ale raportu HTML nie da się wygenerować.

### 1. Wymagania

* **Java** (JRE 8 lub nowszej) – sprawdzamy poleceniem `java -version`,
* Allure CLI **nie instaluje się przez `pip`** i **nie powinno trafiać do `requirements.txt`**. To narzędzie
  środowiska, podobnie jak polecenie `playwright install`.

Instalacja jest opisana w sekcji [Allure CLI – Instalacja](#allure-cli--instalacja).

### 2. Najczęściej używane polecenia

| Polecenie                                                 | Działanie                                                          |
|-----------------------------------------------------------|--------------------------------------------------------------------|
| `allure --version`                                        | sprawdza wersję i czy program jest w `PATH`                        |
| `allure generate allure-results -o allure-report --clean` | generuje statyczny raport do katalogu `allure-report`              |
| `allure open allure-report`                               | otwiera wygenerowany raport w przeglądarce (zatrzymanie: `Ctrl+C`) |
| `allure serve allure-results`                             | generuje raport do katalogu tymczasowego i od razu go otwiera      |

W tym projekcie `allure generate` wywołuje automatycznie `conftest.py` po każdym uruchomieniu `pytest`.

### 3. Allure 2 a Allure 3

Opisane tu Allure CLI to **Allure 2** (wymaga Javy). Istnieje też **Allure 3**, oparte o Node.js (bez Javy), instalowane
przez `npm install -g allure`. W momencie pisania notatek (grudzień 2026) źródła opisywały je jako wersję **beta**,
a polecenia i flagi mogą się różnić od Allure 2. W projekcie nie jest używane.

### Krótka definicja do notatek

> **Allure CLI** – osobny program (wymaga Javy), który generuje raport HTML z wyników zapisanych przez
> `allure-pytest-bdd` w katalogu `allure-results`. Nie jest pakietem Pythona i nie instaluje się przez `pip`.
