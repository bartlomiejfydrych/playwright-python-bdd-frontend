@visual
Feature: Visual appearance of the wish list

  As a logged-in customer
  I want the wish list to look correct
  So that I can see and understand what I am doing in the browser

  Scenario: The empty wish list looks as expected
    Given the customer is logged in and has an empty wish list
    When the customer opens the wish list
    Then the empty wish list matches the visual snapshot

  Scenario: The wish list with products looks as expected
    Given the customer is logged in and has an empty wish list
    And the customer has added these featured products to the wish list:
      | product                 |
      | Skinsheen Bronzer Stick |
      | Benefit Bella Bamba     |
    When the customer opens the wish list
    Then the wish list with products matches the visual snapshot

  Scenario: The wish list counter on the account dashboard looks as expected
    Given the customer is logged in and has an empty wish list
    And the customer has added these featured products to the wish list:
      | product                 |
      | Skinsheen Bronzer Stick |
      | Benefit Bella Bamba     |
    When the customer goes to My Account
    Then the wish list quick link matches the visual snapshot
