import sys
import time
from typing import Literal

from playwright.sync_api import Locator, Page, expect
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot


class BasePage:
    """
    Common elements across store pages (verified on the home page and login page, logged out and logged in):
    header, search box, currency, mini-basket, category menu, and newsletter footer.
    """

    # ==========================================================================================================
    # region VARIABLES
    # ==========================================================================================================

    CURRENCIES = ("USD", "EUR", "GBP")

    # Main categories: name ➤ path
    CATEGORIES = {
        "Apparel & accessories": "68",
        "Makeup": "36",
        "Skincare": "43",
        "Fragrance": "49",
        "Men": "58",
        "Hair Care": "52",
        "Books": "65",
    }
    # Subcategories: names are repeated, so the key is path
    SUBCATEGORIES = {
        "Shoes": "68_69", "T-shirts": "68_70",
        "Makeup > Cheeks": "36_40", "Makeup > Eyes": "36_39",
        "Makeup > Face": "36_38", "Makeup > Lips": "36_41",
        "Makeup > Nails": "36_42", "Makeup > Value Sets": "36_37",
        "Skincare > Eyes": "43_47", "Skincare > Face": "43_46",
        "Skincare > Gift Ideas & Sets": "43_45",
        "Skincare > Hands & Nails": "43_48", "Skincare > Sun": "43_44",
        "Fragrance > Men": "49_51", "Fragrance > Women": "49_50",
        "Men > Body & Shower": "58_63", "Men > Fragrance Sets": "58_59",
        "Men > Pre-Shave & Shaving": "58_61", "Men > Skincare": "58_60",
        "Hair Care > Conditioner": "52_54", "Hair Care > Shampoo": "52_53",
        "Books > Audio CD": "65_66", "Books > Paperback": "65_67",
    }

    # Visual tests: elements covered with a mask on screenshots (selectors relative to the screenshotted element)
    WELCOME_NAME_MASK_SELECTOR = "#customer_menu_top a.menu_account .menu_text"  # first name from .env
    TESTIMONIALS_MASK_SELECTOR = "#testimonialsidebar"  # rotating carousel
    GO_TOP_MASK_SELECTOR = "#gotop"  # floating "back to top" button, its opacity depends on the scroll state

    # endregion
    # ==========================================================================================================

    # ==========================================================================================================
    # region LOCATORS
    # ==========================================================================================================

    def __init__(self, page: Page):
        self.page = page

        # ---
        # TOP
        # ---

        # Whole header (logo, customer menu, top menu, search, currency, mini-basket)
        self.header = page.locator("header")

        # Header (#customer_menu_top changes with session state: logged out ➤ login_or_register_link, logged in ➤ welcome_link)
        self.logo = page.locator("a.logo")
        self.login_or_register_link = page.locator("#customer_menu_top a")  # logged out only
        self.welcome_link = page.locator("#customer_menu_top a.menu_account")  # logged in only: "Welcome back <name>"
        self.welcome_text = page.locator("#customer_menu_top a.menu_account .menu_text")
        self.welcome_logoff_link = page.locator(
            "#customer_menu_top ul.sub_menu a[href*='account/logout']")  # "Not <name>? Logoff"

        # Top menu (#main_menu_top appears once; the second menu is in #categorymenu)
        self.specials_link = page.locator("#main_menu_top a.menu_specials")
        self.account_link = page.locator("#main_menu_top a.menu_account")
        self.login_link = page.locator("#main_menu_top a.menu_login")  # logged out only
        self.logout_link = page.locator("#main_menu_top a.menu_logout")  # logged in only
        self.account_dropdown = page.locator("#main_menu_top li[data-id='menu_account'] ul.sub_menu")
        self.check_order_link = page.locator("#main_menu_top a.menu_order")
        self.cart_link = page.locator("#main_menu_top li[data-id='menu_cart'] a")
        self.checkout_link = page.locator("#main_menu_top a.menu_checkout")

        # Search engine
        self.search_input = page.locator("#filter_keyword")
        self.search_button = page.locator(".button-in-search")
        self.search_category_selected = page.locator("#category_selected")
        self.search_category_options = page.locator(
            "#search-category a[id^='category_']:not(#category_selected)"
        )
        self.search_category_list = self.search_category_options.first.locator("xpath=ancestor::ul[1]")

        # Currency
        self.currency_toggle = page.locator("ul.language a.dropdown-toggle")
        self.currency_options = page.locator("ul.currency a")
        self.currency_list = page.locator("ul.currency")

        # Mini-basket
        self.cart_toggle = page.locator("ul.topcart a.dropdown-toggle")
        self.cart_count = page.locator("ul.topcart span.label-orange")
        self.cart_total = page.locator("ul.topcart span.cart_total")
        self.mini_cart_view_cart_button = page.locator("ul.topcart a[title='View Cart']")
        self.mini_cart_checkout_button = page.locator("ul.topcart a[title='Checkout']")
        self.mini_cart_dropdown = page.locator("ul.topcart .dropdown-menu")
        self.mini_cart_empty_info = page.locator("#top_cart_product_list .empty_cart")

        # ---
        # MID
        # ---

        # Category menu
        self.category_menu = page.locator("#categorymenu")
        self.home_link = page.locator("#categorymenu a.menu_home")
        self.top_categories = page.locator(
            "#categorymenu ul.categorymenu > li > a:not(.menu_home)"
        )

        # ------
        # BOTTOM
        # ------

        # Footer
        self.footer = page.locator("footer")
        self.about_us_block = page.locator("footer .footersocial h2", has_text="About Us")
        self.contact_us_block = page.locator("footer .footersocial h2", has_text="Contact Us")
        self.testimonials_block = page.locator("footer .footersocial h2", has_text="Testimonials")
        self.testimonials = page.locator("#testimonialsidebar li:not(.clone)")
        self.newsletter_section = page.locator("#newslettersignup")
        self.newsletter_email_input = page.locator("#subscribeFrm input[name='email']")
        self.newsletter_submit_button = page.locator("#subscribeFrm button[type='submit']")
        self.footer_about_us_link = page.locator(".footerlinks a[href*='content_id=1']")
        self.footer_privacy_policy_link = page.locator(".footerlinks a[href*='content_id=2']")
        self.footer_return_policy_link = page.locator(".footerlinks a[href*='content_id=3']")
        self.footer_shipping_link = page.locator(".footerlinks a[href*='content_id=4']")
        self.footer_contact_us_link = page.locator(".footerlinks a[href*='content/contact']")
        self.footer_site_map_link = page.locator(".footerlinks a[href*='content/sitemap']")
        self.footer_login_link = page.locator(".footerlinks a[href*='account/login']")  # logged out only
        self.footer_logoff_link = page.locator(".footerlinks a[href*='account/logout']")  # logged in only
        self.facebook_link = page.locator("footer a.facebook")
        self.twitter_link = page.locator("footer a.twitter")
        self.linkedin_link = page.locator("footer a.linkedin")
        self.back_to_top_link = page.locator("#gotop")

        # Message modal
        self.message_modal = page.locator("#msgModal")

    # endregion
    # ==========================================================================================================

    # ==========================================================================================================
    # region METHODS
    # ==========================================================================================================

    # ----------
    # Navigation
    # ----------

    def goto(self, path: str = "/", wait_until: Literal["commit", "domcontentloaded", "load", "networkidle"] = "load"):
        self.page.goto(path, wait_until=wait_until)

    def go_back(self) -> None:
        self.page.go_back()

    def title(self) -> str:
        return self.page.title()

    # ----------------
    # Dynamic locators
    # ----------------

    def currency_option(self, code: str) -> Locator:
        return self.page.locator(f"ul.currency a[href*='currency={code}']")

    def category_link(self, name: str) -> Locator:
        path = self.CATEGORIES[name]
        return self.page.locator(f"#categorymenu a[href$='path={path}']")

    def subcategory_link(self, name: str) -> Locator:
        path = self.SUBCATEGORIES[name]
        return self.page.locator(f"#categorymenu .subcategories a[href$='path={path}']")

    def subcategories_panel(self, name: str) -> Locator:
        # The panel with subcategories is a sibling of the category link, inside the same <li>
        return self.category_link(name).locator("xpath=..").locator(".subcategories")

    def search_category_option(self, name: str) -> Locator:
        return self.page.locator(
            "#search-category a[id^='category_']:not(#category_selected)",
            has_text=name,
        )

    # ---------------
    # Actions: Header
    # ---------------

    def click_logo(self) -> None:
        self.logo.click()

    def click_login_or_register(self) -> None:
        self.login_or_register_link.click()

    def click_welcome_link(self) -> None:
        self.welcome_link.click()

    def click_logoff_from_welcome_menu(self) -> None:
        self.welcome_link.hover()
        self.welcome_logoff_link.click()

    def click_logoff_from_footer(self) -> None:
        self.scroll_to_footer()
        self.footer_logoff_link.click()

    def click_specials(self) -> None:
        self.specials_link.click()

    def click_account(self) -> None:
        self.account_link.click()

    def click_login_from_account_menu(self) -> None:
        self.account_link.hover()
        self.login_link.click()

    def click_logout_from_account_menu(self) -> None:
        self.account_link.hover()
        self.logout_link.click()

    def click_check_your_order(self) -> None:
        self.account_link.hover()
        self.check_order_link.click()

    def click_cart(self) -> None:
        self.cart_link.click()

    def click_checkout(self) -> None:
        self.checkout_link.click()

    def hover_account_menu(self) -> None:
        # A single hover right after a page load sometimes does not open the dropdown (the page is still settling),
        # and expect() cannot repeat the hover itself, so: wait for the load, then hover until the dropdown is open.
        self.page.wait_for_load_state("load")
        for _ in range(3):
            self.account_link.hover()
            try:
                expect(self.account_dropdown).to_be_visible(timeout=1500)
                return
            except AssertionError:
                self.page.mouse.move(0, 0)  # leave the menu, so the next hover fires "mouseenter" again
        # No exception on purpose: the assertion that follows in the test reports what is really visible

    # ---------------------------------------------
    # Actions: search engine, currency, mini-basket
    # ---------------------------------------------

    def search(self, phrase: str, category: str | None = None) -> None:
        self.search_input.click()  # focus otwiera listę kategorii
        if category:
            self.search_category_option(category).click()
        self.search_input.fill(phrase)
        self.search_button.click()

    def search_with_enter(self, phrase: str) -> None:
        self.search_input.fill(phrase)
        self.search_input.press("Enter")

    def change_currency(self, code: str) -> None:
        self.currency_toggle.hover()
        self.currency_option(code).click()

    def focus_search_box(self) -> None:
        self.search_input.click()  # the category list opens on focus

    def open_currency_menu(self) -> None:
        self.currency_toggle.hover()

    def open_mini_cart(self) -> None:
        self.cart_toggle.hover()

    def open_cart_from_mini_cart(self) -> None:
        self.open_mini_cart()
        self.mini_cart_view_cart_button.click()

    def open_checkout_from_mini_cart(self) -> None:
        self.open_mini_cart()
        self.mini_cart_checkout_button.click()

    # -------------------
    # Actions: Categories
    # -------------------

    def click_home(self) -> None:
        self.home_link.click()

    def hover_category(self, name: str) -> None:
        self.category_link(name).hover()  # subcategories expand on hover

    def open_category(self, name: str) -> None:
        self.category_link(name).click()

    def open_subcategory(self, name: str) -> None:
        parent = next(
            cat for cat, pid in self.CATEGORIES.items()
            if self.SUBCATEGORIES[name].startswith(pid + "_")
        )
        self.category_link(parent).hover()  # podkategorie rozwijają się na hover
        self.subcategory_link(name).click()

    # ---------------
    # Actions: footer
    # ---------------

    def scroll_to_footer(self) -> None:
        self.footer.scroll_into_view_if_needed()

    def click_back_to_top(self) -> None:
        self.back_to_top_link.click()

    def subscribe_to_newsletter(self, email: str) -> None:
        self.newsletter_email_input.fill(email)
        self.newsletter_submit_button.click()

    # ---------------
    # Actions: visual
    # ---------------

    def move_mouse_away(self) -> None:
        # The mouse stays where the last click was. If it hovers over a button, the screenshot would show the hover colour
        self.page.mouse.move(0, 0)

    def wait_for_layout_stable(self, container: Locator, checks: int = 4, interval: int = 250,
                               timeout: int = 10_000) -> None:
        # NOTE FOR ME: Układ potrafi się przesuwać jeszcze po evencie "load" (późne doładowania),
        # więc czekamy aż prostokąt kontenera będzie identyczny w kilku kolejnych pomiarach
        deadline = time.monotonic() + timeout / 1000
        previous = None
        stable = 0
        while time.monotonic() < deadline:
            current = container.bounding_box()
            stable = stable + 1 if current is not None and current == previous else 0
            if stable >= checks:
                return
            previous = current
            self.page.wait_for_timeout(interval)
        raise AssertionError(f"Layout of {container} did not stabilise within {timeout} ms (last box: {previous})")

    def wait_for_images_loaded(self, container: Locator) -> None:
        # A screenshot taken before the images are loaded would never match the baseline
        expect(container.locator("img").first).to_be_visible()
        self.page.wait_for_function(
            """(root) => {
                const images = [...root.querySelectorAll('img')];
                return images.length > 0 && images.every(img => img.complete && img.naturalWidth > 0);
            }""",
            arg=container.element_handle(),
        )

    @staticmethod
    def snapshot_file_name(name: str) -> str:
        # Same pattern as the plugin default (name[platform].png): baselines differ per system (fonts, antialiasing)
        return f"{name}[{sys.platform}].png"

    # --------
    # Readings
    # --------

    def welcome_message_text(self) -> str:
        return self.welcome_text.inner_text().strip()

    def cart_items_count(self) -> int:
        return int(self.cart_count.inner_text().strip())

    def cart_total_text(self) -> str:
        return self.cart_total.inner_text().strip()

    def selected_currency_text(self) -> str:
        return self.currency_toggle.inner_text().strip()

    def top_category_names(self) -> list[str]:
        return [t.strip() for t in self.top_categories.all_inner_texts()]

    # endregion
    # ==========================================================================================================

    # ==========================================================================================================
    # region ASSERTIONS
    # ==========================================================================================================

    # -----------------
    # Helper assertions
    # -----------------

    def expect_logged_in(self) -> None:
        expect(self.welcome_link).to_be_visible()
        expect(self.logout_link).to_have_count(1)
        expect(self.login_link).to_have_count(0)

    def expect_logged_out(self) -> None:
        expect(self.login_or_register_link).to_be_visible()
        expect(self.welcome_link).to_have_count(0)
        expect(self.logout_link).to_have_count(0)

    def expect_welcome_message(self, first_name: str) -> None:
        expect(self.welcome_text).to_have_text(f"Welcome back {first_name}")

    def expect_cart_count(self, count: int) -> None:
        expect(self.cart_count).to_have_text(str(count))

    def expect_currency(self, symbol: str) -> None:
        expect(self.currency_toggle).to_contain_text(symbol)

    def expect_login_link_visible(self) -> None:
        expect(self.login_link).to_be_visible()

    def expect_logout_link_absent(self) -> None:
        expect(self.logout_link).to_have_count(0)

    # -----------------
    # Visual assertions
    # -----------------

    def expect_account_menu_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        # The dropdown is open only while the mouse is over ACCOUNT, so here (unlike elsewhere) we do NOT move the mouse
        expect(self.account_dropdown).to_be_visible()
        assert_snapshot(self.account_dropdown, name=self.snapshot_file_name(name))

    def expect_header_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str,
                                       mask_welcome_name: bool = False) -> None:
        # The welcome message (logged in) contains the first name from .env, so it can be covered with a mask
        expect(self.logo).to_be_visible()
        self.wait_for_layout_stable(self.header)
        self.move_mouse_away()
        assert_snapshot(
            self.header,
            name=self.snapshot_file_name(name),
            mask_elements=[self.WELCOME_NAME_MASK_SELECTOR] if mask_welcome_name else [],
        )

    def expect_search_categories_match_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        # The list opens on focus of the search box and closes when it is lost, so we do NOT move the mouse
        expect(self.search_category_options.first).to_be_visible()
        assert_snapshot(self.search_category_list, name=self.snapshot_file_name(name))

    def expect_currency_dropdown_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        # Open only while the mouse is over the currency toggle
        expect(self.currency_list).to_be_visible()
        assert_snapshot(self.currency_list, name=self.snapshot_file_name(name))

    def expect_mini_cart_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        # Open only while the mouse is over the mini-basket; images of added products load a moment later
        expect(self.mini_cart_dropdown).to_be_visible()
        if self.mini_cart_dropdown.locator("img").count():
            self.wait_for_images_loaded(self.mini_cart_dropdown)
        assert_snapshot(self.mini_cart_dropdown, name=self.snapshot_file_name(name))

    def expect_category_menu_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        expect(self.category_menu).to_be_visible()
        self.wait_for_layout_stable(self.category_menu)
        self.move_mouse_away()
        assert_snapshot(self.category_menu, name=self.snapshot_file_name(name))

    def expect_subcategories_match_snapshot(self, assert_snapshot: AssertSnapshot, category: str, name: str) -> None:
        # Open only while the mouse is over the category
        expect(self.subcategories_panel(category)).to_be_visible()
        assert_snapshot(self.subcategories_panel(category), name=self.snapshot_file_name(name))

    def expect_footer_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        # Testimonials are a rotating carousel, so they are covered with a mask
        self.scroll_to_footer()
        expect(self.newsletter_section).to_be_visible()
        self.wait_for_layout_stable(self.footer)
        self.move_mouse_away()
        assert_snapshot(
            self.footer,
            name=self.snapshot_file_name(name),
            mask_elements=[self.TESTIMONIALS_MASK_SELECTOR],
        )

    def expect_newsletter_matches_snapshot(self, assert_snapshot: AssertSnapshot, name: str) -> None:
        self.scroll_to_footer()
        expect(self.newsletter_section).to_be_visible()
        self.move_mouse_away()
        assert_snapshot(self.newsletter_section, name=self.snapshot_file_name(name))

    # endregion
    # ==========================================================================================================
