<div align="center">
  <img src="images/project_banner.jpg" alt="project banner">
</div>

# 📑Information about this repository (for recruiters)

## 📄Description

### 🙋‍♂️Introduction

Welcome to my repository, recruiters.  
Feel free to review its contents at your convenience.  
I'm a **software tester** and I created this repository to learn how to write **Frontend/UI tests** using `Python`
and the `Playwright` framework using the `BDD` (Behavior-driven development) methodology by using `pytest-bdd`.  
Additionally, I also rewrote these tests as standard Playwright tests.

### 📦About repository

- This repository contains **Frontend/UI tests** using `Python`, `Playwright` and `pytest-bdd`
- Tests in BDD and standard format
- Here are tests of a website called [**Automation Test Store**](https://automationteststore.com/),
  which simulates an online store with its behavior
- A list of things I learned are in the later sections of this document.

### 📌Additional notes

- Some of the comments in the repository are in Polish, so that when I come back to it, I can more easily remember and
understand what a given piece of code was about.
- There are also comments in English to explain to you (recruiters) what a given piece of code is about and why I wrote
a certain method/test this way and not another.

### 🫵Note for recruiters

- If any tests seem incomplete or outdated it may mean that the developers may have changed something over time,
  and it's different from what I wrote the tests for.

## 🌐Website covered with tests

[**Automation Test Store**](https://automationteststore.com/) – a website simulating an online store.

## 📊Test Statistics

I know I could do more, but I also don't want to stay on this project too long because I also want to do other things.

### Summary

| Tests type             | Quantity        | Average execution time |
|------------------------|-----------------|------------------------|
| Functional UI BDD      | 146 + 4 ignored | 6 min 41 sec           |
| Visual UI BDD          | 43              | 2 min 34 sec           |
| Functional UI Standard | 146 + 4 ignored | 3 min 44 sec           |
| Visual UI Standard     | 43              | 1 min 8 sec            |

As can be seen, standard tests without a BDD layer are nearly twice as fast.

### Details (tests structure) and test cases

**Legend:**
- ✅ positive
- ❌ negative
- 🔒 security
- ➡️ UI / navigation
- 👁️ visual (screenshot comparison)
- ▫️ example row of a `Scenario Outline`
- 🐞 known application bug

Each `.feature` file has a matching step file with the same name in `tests/steps/functional` (`test_<name>.py`) or `tests/steps/visual` (`test_<name>.py`).

```
├───📁tests
│   └───📁features
│       ├───🥒address_book.feature
│       │   ├───✅ Add, edit and delete a non-default address
│       │   ├───✅ The only saved address remains default when edited to No
│       │   ├───✅ A default address cannot be deleted
│       │   ├───❌ Editing a non-default address keeps it non-default 🐞(known bug)
│       │   ├───❌ Reject invalid values when adding an address
│       │   │   ├───▫️ empty first name
│       │   │   ├───▫️ first name too long
│       │   │   ├───▫️ empty last name
│       │   │   ├───▫️ last name too long
│       │   │   ├───▫️ empty address line
│       │   │   ├───▫️ address line too short
│       │   │   ├───▫️ address line too long
│       │   │   ├───▫️ empty city
│       │   │   ├───▫️ city too short
│       │   │   ├───▫️ city too long
│       │   │   ├───▫️ empty postcode
│       │   │   ├───▫️ postcode too short
│       │   │   ├───▫️ postcode too long
│       │   │   └───▫️ region not selected
│       │   └───❌ Reject invalid values when editing an address
│       │       ├───▫️ empty first name
│       │       ├───▫️ last name too long
│       │       ├───▫️ address line too short
│       │       ├───▫️ city too long
│       │       ├───▫️ postcode too short
│       │       └───▫️ region not selected
│       ├───🥒change_password.feature
│       │   ├───✅ Change password and restore the original password
│       │   └───❌ Reject a password change with invalid input
│       │       ├───▫️ incorrect current password
│       │       ├───▫️ empty current password
│       │       ├───▫️ new password too short
│       │       ├───▫️ new password too long
│       │       ├───▫️ empty new password
│       │       └───▫️ confirmation does not match
│       ├───🥒contact_us.feature
│       │   ├───✅ Send an enquiry with all fields filled in correctly
│       │   ├───✅ Reset a filled-in Contact Us form
│       │   ├───❌ Submit the Contact Us form with all fields empty
│       │   ├───❌ Submit the Contact Us form with one required field empty
│       │   │   ├───▫️ First name
│       │   │   ├───▫️ Email
│       │   │   └───▫️ Enquiry
│       │   ├───❌ Submit the Contact Us form with an invalid email address
│       │   │   ├───▫️ plainaddress
│       │   │   ├───▫️ user@
│       │   │   ├───▫️ @example.com
│       │   │   └───▫️ user@@example.com
│       │   ├───❌ Submit the Contact Us form with a first name outside the allowed length
│       │   │   └───▫️ 2 characters
│       │   ├───❌ Submit the Contact Us form with an enquiry outside the allowed length
│       │   │   └───▫️ 3001 characters
│       │   ├───❌ Reject an email address with a comma instead of a dot 🐞(known bug)
│       │   ├───❌ Reject a first name longer than 32 characters 🐞(known bug)
│       │   └───❌ Reject an enquiry shorter than 10 characters 🐞(known bug)
│       ├───🥒edit_account_details.feature
│       │   ├───✅ Update all editable account details and restore the original data
│       │   ├───✅ Clear the optional telephone and fax and restore the original data
│       │   ├───❌ Reject invalid first name
│       │   │   ├───▫️ empty
│       │   │   └───▫️ longer than 32 chars
│       │   ├───❌ Reject invalid last name
│       │   │   ├───▫️ empty
│       │   │   └───▫️ longer than 32 chars
│       │   └───❌ Reject invalid e-mail address
│       │       ├───▫️ empty
│       │       ├───▫️ missing at sign
│       │       ├───▫️ missing domain
│       │       └───▫️ missing username
│       ├───🥒login.feature
│       │   ├───✅ Log in with valid credentials
│       │   ├───❌ Login is rejected for wrong credentials
│       │   │   ├───▫️ wrong login, valid password
│       │   │   ├───▫️ valid login, wrong password
│       │   │   ├───▫️ wrong login, wrong password
│       │   │   ├───▫️ e-mail-like login that does not exist
│       │   │   └───▫️ valid login, password in different case
│       │   ├───❌ Login is rejected when a required field is empty
│       │   │   ├───▫️ empty login
│       │   │   ├───▫️ empty password
│       │   │   └───▫️ both fields empty
│       │   ├───❌ Login is rejected when a field contains only spaces
│       │   │   ├───▫️ login of spaces only
│       │   │   ├───▫️ password of spaces only
│       │   │   └───▫️ both fields spaces only
│       │   ├───❌ Login is rejected for special characters, unicode and very long values
│       │   │   ├───▫️ special characters in login
│       │   │   ├───▫️ special characters in password
│       │   │   ├───▫️ unicode (Polish) in both fields
│       │   │   ├───▫️ 1000-char login
│       │   │   ├───▫️ 1000-char password
│       │   │   └───▫️ 1000-char login and password
│       │   ├───❌ Login is not vulnerable to injection payloads
│       │   │   ├───▫️ SQL injection in both fields
│       │   │   ├───▫️ SQL comment in login (admin'--)
│       │   │   ├───▫️ XSS script in login
│       │   │   ├───▫️ XSS script in password
│       │   │   └───▫️ XSS img onerror in login
│       │   ├───❌ Credentials are not exposed in the URL after a failed login
│       │   ├───❌ Failed login does not grant access to My Account
│       │   ├───❌ Guest is redirected to the login page when opening My Account
│       │   ├───❌ Pressing Enter in the password field submits the login form
│       │   ├───➡️ Login page displays the expected form elements
│       │   ├───➡️ Breadcrumb shows the path to the login page
│       │   ├───➡️ User can open password recovery
│       │   ├───➡️ User can open login name recovery
│       │   ├───➡️ User can start account registration
│       │   └───➡️ Home breadcrumb leads to the home page
│       ├───🥒logout.feature
│       │   ├───✅ Log out using <method>
│       │   │   ├───▫️ Account Dashboard side menu: Logoff
│       │   │   ├───▫️ ACCOUNT menu: LOGOUT
│       │   │   ├───▫️ welcome message menu: Logoff
│       │   │   └───▫️ footer: Logoff
│       │   ├───🔒 Account pages are not accessible after logging out
│       │   ├───🔒 The browser Back button does not bring back the account after logging out
│       │   └───✅ Basket contents are restored after logging out and logging back in
│       ├───🥒product_tags.feature
│       │   └───✅ Clicking a product tag shows the products assigned to that tag
│       ├───🥒purchase.feature
│       │   └───✅ Purchase multiple products, remove one, confirm the order and verify the empty basket
│       ├───🥒register.feature
│       │   ├───✅ Register a new account with the whole form filled in
│       │   ├───❌ Submit an empty form with the privacy policy accepted
│       │   ├───❌ Submit an empty form without accepting the privacy policy
│       │   ├───❌ Submit a valid form without accepting the privacy policy
│       │   ├───❌ Submit the form with one required field left empty
│       │   │   ├───▫️ First Name
│       │   │   ├───▫️ Last Name
│       │   │   ├───▫️ E-Mail
│       │   │   ├───▫️ Address 1
│       │   │   ├───▫️ City
│       │   │   ├───▫️ Region / State
│       │   │   ├───▫️ ZIP Code
│       │   │   ├───▫️ Login name
│       │   │   └───▫️ Password
│       │   ├───❌ Submit the form with an invalid e-mail address
│       │   │   ├───▫️ plainaddress
│       │   │   ├───▫️ user@
│       │   │   ├───▫️ @example.com
│       │   │   ├───▫️ user@@example.com
│       │   │   └───▫️ user@example,com
│       │   ├───❌ Submit the form with a value outside the allowed length
│       │   │   ├───▫️ First Name: 33 chars
│       │   │   ├───▫️ Last Name: 33 chars
│       │   │   ├───▫️ Address 1: 2 chars
│       │   │   ├───▫️ Address 1: 129 chars
│       │   │   ├───▫️ City: 2 chars
│       │   │   ├───▫️ City: 129 chars
│       │   │   ├───▫️ ZIP Code: 2 chars
│       │   │   ├───▫️ Login name: 4 chars
│       │   │   ├───▫️ Login name: 65 chars
│       │   │   ├───▫️ Password: 3 chars
│       │   │   └───▫️ Password: 21 chars
│       │   ├───❌ Submit the form with forbidden characters in the login name
│       │   │   ├───▫️ space
│       │   │   ├───▫️ @ sign
│       │   │   ├───▫️ exclamation mark
│       │   │   └───▫️ Polish diacritics
│       │   ├───❌ Submit the form with a password confirmation that does not match
│       │   ├───❌ Register with an e-mail address that is already registered
│       │   ├───❌ Register with a login name that is already taken
│       │   ├───➡️ Open and close the privacy policy window
│       │   ├───➡️ Go to the login page from the registration page
│       │   └───➡️ Regions are reloaded after changing the country
│       ├───🥒review.feature
│       │   ├───❌ Do not submit an empty review form
│       │   └───❌ Do not submit a review with valid data and a wrong CAPTCHA code
│       ├───🥒search.feature
│       │   ├───✅ Find a product by its full name without selecting a category
│       │   ├───✅ Find a product by its full name within its category
│       │   ├───✅ Find a product by a partial name
│       │   ├───✅ Find products by a common keyword
│       │   ├───✅ Find a product using the Enter key
│       │   ├───❌ Do not find a product outside the selected category
│       │   │   ├───▫️ Makeup
│       │   │   ├───▫️ Skincare
│       │   │   ├───▫️ Men
│       │   │   └───▫️ Books
│       │   └───❌ No products are found for a nonexistent product name
│       ├───🥒wishlist.feature
│       │   └───✅ Manage the wish list and move a product to the cart
│       └───📂visual
│           ├───🥒address_book_visual.feature
│           │   ├───👁️ The new address form looks as expected
│           │   ├───👁️ The validation error looks as expected
│           │   └───👁️ A new address entry looks as expected
│           ├───🥒base_page_visual.feature
│           │   ├───👁️ The header of a logged-out visitor looks as expected
│           │   ├───👁️ The header of a logged-in customer looks as expected
│           │   ├───👁️ The ACCOUNT menu of a logged-in customer looks as expected
│           │   ├───👁️ The search category list looks as expected
│           │   ├───👁️ The currency list looks as expected
│           │   ├───👁️ The empty mini-basket looks as expected
│           │   ├───👁️ The mini-basket with a product looks as expected
│           │   ├───👁️ The category menu looks as expected
│           │   └───👁️ The footer looks as expected
│           ├───🥒change_password_visual.feature
│           │   ├───👁️ The Change password form looks as expected
│           │   └───👁️ The validation errors look as expected
│           ├───🥒contact_us_visual.feature
│           │   ├───👁️ The Contact Us form looks as expected
│           │   ├───👁️ The validation errors look as expected
│           │   └───👁️ The enquiry success page looks as expected
│           ├───🥒edit_account_details_visual.feature
│           │   ├───👁️ The Edit account details form looks as expected
│           │   └───👁️ The validation errors look as expected
│           ├───🥒login_visual.feature
│           │   ├───👁️ The Login page looks as expected
│           │   └───👁️ The login error looks as expected
│           ├───🥒logout_visual.feature
│           │   ├───👁️ The Account Logout page looks as expected
│           │   └───👁️ The ACCOUNT menu of a logged-out customer looks as expected
│           ├───🥒product_tags_visual.feature
│           │   ├───👁️ The Tags tab looks as expected
│           │   └───👁️ The search results for a tag look as expected
│           ├───🥒purchase_visual.feature
│           │   ├───👁️ The empty basket looks as expected
│           │   ├───👁️ The basket with products looks as expected
│           │   ├───👁️ The checkout confirmation looks as expected
│           │   └───👁️ The order success page looks as expected
│           ├───🥒register_visual.feature
│           │   ├───👁️ The registration form looks as expected
│           │   ├───👁️ The filled registration form looks as expected
│           │   ├───👁️ The validation errors look as expected
│           │   ├───👁️ The privacy policy error looks as expected
│           │   └───👁️ The account created page looks as expected
│           ├───🥒review_visual.feature
│           │   ├───👁️ The Reviews tab looks as expected
│           │   ├───👁️ The CAPTCHA error after an empty submit looks as expected
│           │   └───👁️ The review form with a wrong CAPTCHA code looks as expected
│           ├───🥒search_visual.feature
│           │   ├───👁️ The search results for a keyword look as expected
│           │   ├───👁️ The search criteria show the selected category
│           │   └───👁️ The page without results looks as expected
│           └───🥒wishlist_visual.feature
│               ├───👁️ The empty wish list looks as expected
│               ├───👁️ The wish list with products looks as expected
│               └───👁️ The wish list counter on the account dashboard looks as expected
```

## 🧰Frameworks and technologies used

### General

- PyCharm
- Python 3.14.5
- Dotenv Python (`python-dotenv`) (account data and credentials kept in `.env`)
- Claude (Anthropic) and ChatGPT (for refactor and complicated methods)

### Frontend (UI tests)

- Playwright for Python (sync API)
  - Page Object Model (`src/pages`)
  - Login through plain HTTP requests (`playwright.request`) and reusing the logged-in state (`storage_state`), so tests do not repeat the login step
  - Trace, video and screenshot retained on failure
- pytest-playwright (Playwright fixtures for pytest: `page`, `browser_context_args`, `new_context`)
- pytest-base-url (`base_url` set in `pytest.ini`)
- Visual regression tests:
  - pytest-playwright-visual-snapshot (`assert_snapshot`, baseline screenshots stored in the repo)
  - Pillow + pixelmatch (image comparison used by the plugin)

### Tests

- Test runner:
  - pytest
    - Custom markers (`positive`, `negative`, `smoke`, `visual`, `e2e`, ...) for running selected groups of tests
- BDD:
  - pytest-bdd (Gherkin `.feature` files + step definitions, `Scenario Outline` with `Examples`)
  - Gherkin terminal reporter (BDD steps shown in the console)
- Plain Playwright tests without the BDD layer (`tests/plain_playwright`) for comparison
- Faker
- Plain `assert` statements and Playwright `expect` (auto-waiting assertions)
- Allure Report:
  - allure-pytest-bdd
  - allure-python-commons
  - Custom plugin `allure_plain_reporter.py` (Allure results also for plain Playwright tests)
  - Allure CLI (report generated after the test run)

## 🎯What I learned and what I practiced

### General

- Managing your work by writing a list of steps/goals to accomplish
- Refactor and optimize code with `Claude (Anthropic)` and `ChatGPT`
- Noting down information that I consider important, both in notes (`documents/`)
  and in the code (`NOTE FOR ME` comments)
- Writing documentation next to the code: notes explaining the project configuration, the Allure setup and the visual tests
- Solving environment problems step by step and writing the solutions down
  (unusual project path, `WindowsApps` Python error, duplicated `--alluredir` option)

### Project

- Project setup (Python interpreter, virtual environment, etc.)
- Setting `.gitignore` file for Python files and more (reports, test artifacts, `.env`)
- Adding dependencies to `requirements.txt` and installing them with `pip`
- Pinning exact dependency versions in `requirements.txt`
- Finding out what each framework/dependency/plugin is responsible for
- Using environment variables (`.env`) with `python-dotenv` and providing `.env.example` as a template
- Configuring `pytest.ini` (`addopts`, `testpaths`, `pythonpath`, `base_url`, `markers`, plugin options)
- Splitting the code into layers: page objects (`src/pages`), configuration (`src/configuration`), login helper (`src/api`) and tests (`tests`)
- Installing the Allure CLI (including its Java requirement) and the Allure plugin for IDE

### Python

- Using the Page Object Model with a class hierarchy (`BasePage` → `AccountBasePage` → specific pages)
- Grouping code in files with `# region` blocks (variables, locators, methods) for readability
- Using class constants and dictionaries for data shared by many pages (e.g. categories, currencies)
- Using `@dataclass` and `Literal` type hints
- Managing file paths with `pathlib.Path`
- Reading configuration with a property reader (system environment ➤ `.env` ➤ default ➤ error with a clear message)
- Generating unique test data with `uuid` and secure random passwords with `secrets`
- Using generators and `yield` in fixtures and hooks
- Using regular expressions (`re`) to build flexible locators and assertions
- Writing small helper functions (e.g. waiting until the layout stops moving)

### Tests

- Writing BDD tests with `pytest-bdd` and Gherkin (`Feature`, `Background`, `Scenario`, `Scenario Outline` + `Examples`)
- Linking `.feature` files with step definitions using `scenarios()`, `parsers.parse` and `target_fixture`
- Passing larger sets of data to steps using `datatable`
- Using tags in `.feature` files as `pytest` markers (`@positive`, `@negative`, `@smoke`, `@visual`, `@e2e`) to run specific groups of tests
- Organization of tests: positive and negative scenarios, validation, security, UI, navigation
- Writing the same tests twice (BDD and plain Playwright) and comparing the amount of code and the execution time
- Writing parameterized tests with `@pytest.mark.parametrize` in plain Playwright tests
- Using Playwright web-first assertions with auto-waiting (`expect(...).to_be_visible()`, `to_have_text()`, `to_have_url()`, etc.)
- Choosing stable locators (roles, text, CSS) and handling dynamic elements
- Handling JavaScript dialogs (`confirm()`) in Playwright
- Using `pytest.skip` when a test precondition cannot be met
- Marking known application bugs with `@known_bug` ➤ `xfail(strict=True, raises=AssertionError)`,
  so the test fails as soon as the bug is fixed
- Restoring the original data after tests that change the account (edit account details, change password)
- Registering a new user with a temporary e-mail address (external page)
- Testing a CAPTCHA and understanding why it cannot be automated
- Logging in once through HTTP requests (`playwright.request`) and reusing the logged-in state (`storage_state`)
  in a session-scoped fixture, with isolated browser contexts per test
- Using Playwright's `new_context` fixture so that tracing, video, screenshots and `base_url` keep working
- Writing fixtures with different scopes (`session`, function) and customizing `browser_context_args` (fixed viewport)
- Writing `pytest` hooks (`pytest_configure`, `pytest_collection_modifyitems`, `pytest_sessionstart`,
  `pytest_runtest_setup/teardown` as `hookwrapper`, `pytest_terminal_summary`) and storing data with `pytest.StashKey`
- Configuring `Allure Report` for BDD tests (`allure-pytest-bdd`)
- Writing my own `pytest` plugin so that plain Playwright tests also appear in the `Allure Report`
- Attaching trace, video and screenshots (only for failed tests) to the `Allure Report`
- Generating the `Allure Report` automatically after the test run
- Adding `environment.properties` (browser, Python, OS, base URL) to the report
- Debugging failed tests with Playwright Trace Viewer

### UI tests (Frontend)

- Playwright for Python (sync API)
- Visual regression tests with `pytest-playwright-visual-snapshot` (baseline screenshots stored in the repo)
- Making screenshots repeatable: fixed viewport, masking dynamic elements (welcome name, testimonials carousel,
  "back to top" button), waiting for images to load and for the layout to stabilize
- Analyzing failed screenshot comparisons (actual, expected and diff images)
- Testing common elements of all pages (header, menus, mini-basket, footer) in logged-out and logged-in states
- Testing form validation (empty fields, invalid e-mails, too short/long values, forbidden characters)
- Testing security basics on the login page (SQL injection and XSS payloads, credentials not exposed in the URL,
  access to My Account without logging in)
- Testing the browser Back button and the session after logging out
- Writing an end-to-end purchase test (basket, checkout confirmation, order success page)
- Analyzing the cookie-based session of the application

## ️▶️How to run tests

### Prerequisites

Make sure you have installed:
- Python 3.14 (the project was developed on 3.14.5, older versions were not checked)
- pip (comes bundled with Python)
- Git (or you can download the repository as a ZIP file)
- PyCharm (recommended, optional)
- Java 8+ and Allure CLI (optional, only to generate and open the test report; the tests themselves do not need them)

You also need:
- An internet connection (the tests run against the public demo store https://automationteststore.com/)
- Your own customer account in that store (see step 8 below)

By default:
- BDD tests (`tests/steps`), plain Playwright tests (`tests/plain_playwright`) and visual tests are executed
- Tests run in headless Chromium with a fixed viewport of 1920x1080
- Scenarios tagged `@known_bug` are expected to fail (`xfail`) and are reported as such, not as errors
- All tests use one shared account, so run them one after another (not in parallel)

### Steps

1. Install **Python** (3.14 or newer)
2. Download this repository from **GitHub** to your computer:
   - `git clone https://github.com/bartlomiejfydrych/playwright-python-bdd-frontend.git`
3. Open this project in your **IDE**
4. (Recommended) Create and activate a virtual environment:
   - `python -m venv venv`
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
5. Install dependencies:
   - `pip install -r requirements.txt`
6. Download the browsers used by Playwright (one-time step, `pip` does not install them):
   - `playwright install chromium`
7. In the root directory of the project copy the file `.env.example` and paste it in the same place as a file named `.env`
8. Register a new customer account in the store:  
   https://automationteststore.com/index.php?rt=account/create  
   Then fill in `.env` with **exactly the same data** you used during registration:
   - `ACCOUNT_FIRST_NAME`, `ACCOUNT_LAST_NAME`, `ACCOUNT_E_MAIL`, `ACCOUNT_TELEPHONE`
   - `ACCOUNT_FAX`, `ACCOUNT_COMPANY`, `ACCOUNT_ADDRESS_2` (optional, can stay empty)
   - `ACCOUNT_ADDRESS_1`, `ACCOUNT_CITY`, `ACCOUNT_REGION_STATE`, `ACCOUNT_ZIP_CODE`, `ACCOUNT_COUNTRY`
   - `ACCOUNT_LOGIN_NAME`, `ACCOUNT_PASSWORD`
   - `ACCOUNT_SUBSCRIBE` (whether you subscribed to the newsletter during registration)
9. (Optional) Install **Java** and **Allure CLI**, if you want the HTML report generated automatically after the run
   (`pip` does not install them, and the tests themselves work without them):
   1. Check Java: `java -version`. If it is missing, install Java 8 or newer (e.g. Temurin from https://adoptium.net/)
   2. Download the latest `allure-<version>.zip` from https://github.com/allure-framework/allure2/releases
      and unpack it in a permanent place (e.g. `C:\Tools\allure`)
   3. Add the `bin` directory (e.g. `C:\Tools\allure\bin`) to your `Path` environment variable
      and **restart** the terminal and the IDE
   4. Check the installation: `allure --version`

   (Alternatively, on Windows you can use `scoop install allure`, if you have Scoop.
   A more detailed description in Polish: [documents/project-configuration/README.md](documents/project-configuration/README.md))

> ⚠️ Visual tests compare screenshots with baseline images stored in `tests/snapshots`.
> The baselines in this repository were created on **Windows** (`[win32]` in the file names).
> On another system there are no baselines to compare with, so either create your own ones
> or skip the visual tests (`pytest -m "not visual"`).

> ⚠️ Some tests change data of your account (and restore it afterwards), and registration tests create
> new accounts in the public demo store. Use a dedicated account, not one that you care about.

### Run via IDE

1. Right-click on the `tests` directory
2. Click `Run 'pytest in tests'`

(To run only one area, right-click a single file, e.g. `tests/steps/functional/test_login.py`.)

### Run via Console

1. Open console in the project's root directory (with the virtual environment activated)
2. `pytest`

Useful variants:

| What                         | Command                                                      |
|------------------------------|--------------------------------------------------------------|
| Only BDD tests               | `pytest tests/steps`                                         |
| Only plain Playwright tests  | `pytest tests/plain_playwright`                              |
| Only visual tests            | `pytest -m visual`                                           |
| Everything except visual     | `pytest -m "not visual"`                                     |
| Only smoke tests             | `pytest -m smoke`                                            |
| Only positive/negative tests | `pytest -m positive` / `pytest -m negative`                  |
| One area (e.g. login)        | `pytest tests/steps/functional/test_login.py`                |
| Watch the browser            | `pytest --headed`                                            |

Available markers are listed in `pytest.ini`.

### Test report

After each run the results are saved in `allure-results`. If Allure CLI is installed, the HTML report is generated
automatically in `allure-report`. Open it with:

`allure open allure-report`

Traces, videos and screenshots of failed tests are attached to the report.
A trace can also be opened with `playwright show-trace <file>`.

## 🖼️Screenshots from project

### BDD tests in console

<div align="center">
  <img src="images/bdd_console.png" alt="BDD tests in console">
</div>

### Allure – All functional tests and example details

<div align="center">
  <img src="images/bdd_functional.png" alt="All functional tests in Allure">
</div>

<div align="center">
  <img src="images/bdd_functional_details.png" alt="Functional test details in Allure">
</div>

### Allure – Visual tests example details

<div align="center">
  <img src="images/bdd_visual_details.png" alt="Visual tests example details in Allure">
</div>

### Allure – Example of comparing screenshots and including a video in a report

<div align="center">
  <img src="images/bdd_screenshot_comparison.png" alt="Example of comparing screenshots in Allure">
</div>

<div align="center">
  <img src="images/bdd_video.png" alt="Including a video in Allure">
</div>
