import re
from pathlib import Path

import pytest
from typing import Any
from allure_commons.lifecycle import AllureLifecycle
from allure_commons.model2 import Label, Parameter, Status
from allure_commons.types import AttachmentType, LabelType
from allure_commons.utils import host_tag, md5, now, platform_label, represent, thread_tag, uuid4
from allure_pytest_bdd.pytest_bdd_listener import PytestBDDListener
from allure_pytest_bdd.utils import (
    attach_data,
    get_allure_labels,
    get_allure_links,
    get_allure_title_of_test,
    get_pytest_report_status,
    get_scenario_status_details,
    iter_pytest_tags,
)

# NOTE FOR ME: Po co ten plik?
# `allure-pytest-bdd` tworzy wynik w Allure tylko dla scenariuszy BDD (nasłuchuje na hooki pytest-bdd). Zwykłe testy
# (tests/plain_playwright) nie miałyby wyniku w raporcie, a `allure.attach` w `tests/conftest.py` rzucałby
# `KeyError: None`. Nie można dołożyć pluginu `allure-pytest`, bo oba definiują opcję `--alluredir` i wykluczają się.
# Dlatego ten mały plugin robi to samo dla zwykłych testów: otwiera wynik testu, ustawia status i etykiety, a na końcu
# zapisuje go przez TEN SAM `AllureLifecycle`, którego używa `allure-pytest-bdd`. Dzięki temu działają też załączniki
# dodawane w `tests/conftest.py` (trace, wideo, screenshot, stdout) i `allure.attach` w samych testach.
#
# Plugin rejestruje się w `tests/conftest.py` (`pytest_configure`). Nie robi nic dla scenariuszy BDD i bez `--alluredir`.

PLAIN_EPIC = "Plain Playwright"
PLAIN_TAG = "plain"


def _humanize(text: str) -> str:
    """'test_login_with_valid_credentials' -> 'Login with valid credentials'."""
    text = re.sub(r"^test_", "", text).replace("_", " ").strip()
    return text[:1].upper() + text[1:]


def _param_value(value: object) -> str:
    # Functions (e.g. get_account_password passed to `parametrize`) have an address in their repr, which would change
    # on every run and break the history id of the test, so for them we use the name.
    if callable(value) and hasattr(value, "__name__"):
        return value.__name__
    return represent(value)


class PlainTestAllureReporter:
    """Reports plain (non-BDD) pytest tests to Allure, next to the BDD scenarios."""

    def __init__(self, config: pytest.Config) -> None:
        self._config = config
        self._lifecycle: AllureLifecycle | None = None
        self._lifecycle_searched = False
        self._uuids: dict[str, str] = {}
        self._host = host_tag()
        self._thread = thread_tag()

    def _get_lifecycle(self) -> AllureLifecycle | None:
        # Without `--alluredir` allure-pytest-bdd registers nothing, so there is no lifecycle and we do nothing.
        if not self._lifecycle_searched:
            self._lifecycle_searched = True
            for plugin in self._config.pluginmanager.get_plugins():
                if isinstance(plugin, PytestBDDListener):
                    self._lifecycle = plugin.lifecycle
                    break
        return self._lifecycle

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_setup(self, item: pytest.Item) -> None:
        lifecycle = self._get_lifecycle()
        if lifecycle is None:
            return
        # NOTE FOR ME: `isinstance` zamiast osobnej funkcji, bo tylko on zawęża typ `item` do `pytest.Function`
        # (tylko ta klasa ma `originalname`). Scenariusze BDD mają na funkcji `__scenario__` i je pomijamy.
        if not isinstance(item, pytest.Function) or hasattr(item.obj, "__scenario__"):
            return

        module_path = item.nodeid.split("::")[0]
        parts = Path(module_path).parts
        module_title = _humanize(Path(module_path).stem)
        function_name = item.originalname or item.name
        full_name = f"{module_path}::{function_name}"

        # `callspec` exists only for parametrized tests. Typed as Any, because PyCharm does not narrow `Any | None`.
        callspec: Any = getattr(item, "callspec", None)
        params = dict(callspec.params) if callspec is not None else {}
        title = get_allure_title_of_test(item, params) or _humanize(function_name)
        if callspec is not None:
            title = f"{title} [{callspec.id}]"

        uuid = uuid4()
        self._uuids[item.nodeid] = uuid
        test_case_id = md5(full_name)
        parameters = [Parameter(name=name, value=_param_value(value)) for name, value in params.items()]

        with lifecycle.schedule_test_case(uuid=uuid) as test_result:
            test_result.fullName = full_name
            test_result.titlePath = [*parts[:-1], module_title]
            test_result.name = title
            test_result.start = now()
            test_result.testCaseId = test_case_id
            test_result.historyId = f"{test_case_id}.{md5(*(p.value for p in sorted(parameters, key=lambda p: p.name)))}"
            test_result.parameters.extend(parameters)
            test_result.links.extend(get_allure_links(item))
            test_result.labels.extend([
                Label(name=LabelType.HOST, value=self._host),
                Label(name=LabelType.THREAD, value=self._thread),
                Label(name=LabelType.FRAMEWORK, value="pytest"),
                Label(name=LabelType.LANGUAGE, value=platform_label()),
                # Grouping in the report: Behaviors (epic > feature) and Suites (parent suite > suite)
                Label(name=LabelType.EPIC, value=PLAIN_EPIC),
                Label(name=LabelType.FEATURE, value=module_title),
                Label(name=LabelType.PARENT_SUITE, value=PLAIN_EPIC),
                Label(name=LabelType.SUITE, value=module_title),
                Label(name=LabelType.TAG, value=PLAIN_TAG),
            ])
            test_result.labels.extend(get_allure_labels(item))
            test_result.labels.extend(Label(name=name, value=value) for name, value in iter_pytest_tags(item))

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item: pytest.Item, call: pytest.CallInfo):
        report = (yield).get_result()

        uuid = self._uuids.get(item.nodeid)
        lifecycle = self._get_lifecycle()
        if uuid is None or lifecycle is None:
            return

        excinfo = call.excinfo
        status = get_pytest_report_status(report, excinfo)
        status_details = get_scenario_status_details(report, excinfo)

        # The same status rules as in allure-pytest-bdd: the first failure wins, a later phase can only make it worse
        with lifecycle.update_test_case(uuid=uuid) as test_result:
            if test_result:
                if report.when == "setup":
                    test_result.status = status
                    test_result.statusDetails = status_details

                if report.when == "call" and (test_result.status is None or test_result.status == Status.PASSED):
                    test_result.status = status
                    test_result.statusDetails = status_details

                if report.when == "teardown":
                    if test_result.status == Status.PASSED and status in [Status.FAILED, Status.BROKEN]:
                        test_result.status = status
                        test_result.statusDetails = status_details
                    if report.caplog:
                        attach_data(lifecycle, report.caplog, "log", AttachmentType.TEXT, None)
                    if report.capstdout:
                        attach_data(lifecycle, report.capstdout, "stdout", AttachmentType.TEXT, None)
                    if report.capstderr:
                        attach_data(lifecycle, report.capstderr, "stderr", AttachmentType.TEXT, None)
                    test_result.stop = now()

        if report.when == "teardown":
            lifecycle.write_test_case(uuid=uuid)
            del self._uuids[item.nodeid]
