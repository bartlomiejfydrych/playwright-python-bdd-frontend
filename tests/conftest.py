import platform
import shutil
import subprocess
from pathlib import Path

import allure
import pytest
from allure_commons.types import AttachmentType
from playwright.sync_api import Page, Playwright, StorageState

from src.api.auth import login_via_api


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Fixed window size, so that screenshots always have the same dimensions
    return {**browser_context_args, "viewport": {"width": 1920, "height": 1080}}


class AuthSession:
    """
    Storage state shared by all tests (one API login per run) that can be refreshed.

    NOTE FOR ME: Wylogowanie (test_logout) może po stronie serwera unieważnić sesję współdzieloną przez wszystkie testy.
    Dlatego test wylogowania po sobie wywołuje `refresh()`, a kolejne testy dostają świeżo zalogowany stan.
    """

    def __init__(self, playwright: Playwright, base_url: str):
        self._playwright = playwright
        self._base_url = base_url
        self.state: StorageState = login_via_api(playwright, base_url)

    def refresh(self) -> None:
        self.state = login_via_api(self._playwright, self._base_url)


@pytest.fixture(scope="session")
def auth_session(playwright: Playwright, base_url: str) -> AuthSession:
    return AuthSession(playwright, base_url)


@pytest.fixture
def logged_in_page(new_context, auth_session: AuthSession) -> Page:
    """
    A page with the authenticated storage state, isolated per test.

    NOTE FOR ME: Kontekst tworzymy przez fixture `new_context` z pytest-playwright (a nie przez `browser.new_context`),
    dzięki temu działają `--tracing`, `--screenshot`, `--video`, `base_url` i automatyczne zamykanie kontekstu.
    """
    context = new_context(storage_state=auth_session.state)
    return context.new_page()


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    # Scenarios tagged @known_bug describe the CORRECT behaviour that the store currently violates.
    # strict=True: once the store is fixed the test starts passing (XPASS) and fails the run,
    # which is the signal to remove the tag and the workaround steps in the other scenarios.
    # raises=AssertionError: an xfail must not hide unrelated errors (timeouts, missing elements, typos).
    for item in items:
        if item.get_closest_marker("known_bug"):
            item.add_marker(pytest.mark.xfail(
                reason="Known store defect: the scenario describes the correct behaviour that the store violates",
                strict=True,
                raises=AssertionError,
            ))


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
    ".zip": AttachmentType.ZIP,
    # Playwright trace; open it with `playwright show-trace <file>` or https://trace.playwright.dev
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
    # NOTE FOR ME: `allure-pytest-bdd` tworzy wynik w Allure tylko dla scenariuszy BDD. Zwykły test (tests/plain_playwright)
    # nie ma wyniku, do którego można dodać załącznik, więc `allure.attach` rzuciłby `KeyError: None` i zamienił każdy
    # nieudany zwykły test w dodatkowy ERROR w teardown. Pliki z błędem (trace, wideo, screenshot) i tak zostają
    # w katalogu `test-results`, tylko nie trafiają do raportu Allure.
    if not hasattr(getattr(item, "obj", None), "__scenario__"):
        return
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
        terminalreporter.write_line(f"Allure report generated. Open it with: allure open {ALLURE_REPORT_DIR}",
                                    green=True)
    else:
        terminalreporter.write_line(f"Allure report generation failed:\n{result.stdout}{result.stderr}", red=True)

# endregion
# ==========================================================================================================
