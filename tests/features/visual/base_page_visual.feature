@visual
Feature: Visual appearance of the elements common to all store pages

  As a customer
  I want the header, menus, mini-basket and footer to look correct
  So that I can see and understand what I am doing in the browser

  # NOTE FOR ME: Elementy wspólne (BasePage) sprawdzamy raz, na stronie głównej, a nie na każdej podstronie.

  Scenario: The header of a logged-out visitor looks as expected
    Given the visitor opens the home page
    Then the header matches the visual snapshot

  Scenario: The header of a logged-in customer looks as expected
    Given the customer is logged in and is on the home page
    Then the header with the welcome name masked matches the visual snapshot

  Scenario: The ACCOUNT menu of a logged-in customer looks as expected
    Given the customer is logged in and is on the home page
    When the customer hovers over the ACCOUNT menu
    Then the ACCOUNT menu of the logged-in customer matches the visual snapshot

  Scenario: The search category list looks as expected
    Given the visitor opens the home page
    When the visitor focuses the search box
    Then the search category list matches the visual snapshot

  Scenario: The currency list looks as expected
    Given the visitor opens the home page
    When the visitor hovers over the currency selector
    Then the currency list matches the visual snapshot

  Scenario: The empty mini-basket looks as expected
    Given the customer is logged in and has an empty basket
    When the customer hovers over the mini-basket
    Then the mini-basket matches the visual snapshot as empty

  Scenario: The mini-basket with a product looks as expected
    Given the customer is logged in and has an empty basket
    And the customer has added these featured products to the basket:
      | product                 | quantity |
      | Skinsheen Bronzer Stick | 1        |
    When the customer returns to the home page
    And the customer hovers over the mini-basket
    Then the mini-basket matches the visual snapshot with the product

  Scenario: The category menu looks as expected
    Given the visitor opens the home page
    Then the category menu matches the visual snapshot
    When the visitor hovers over the "Makeup" category
    Then the subcategories of the "Makeup" category match the visual snapshot

  Scenario: The footer looks as expected
    Given the visitor opens the home page
    Then the footer matches the visual snapshot
    And the newsletter section matches the visual snapshot
