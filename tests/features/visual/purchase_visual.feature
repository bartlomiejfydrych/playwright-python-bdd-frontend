@visual
Feature: Visual appearance of the purchase

  As a logged-in customer
  I want the basket, the checkout confirmation and the order success pages to look correct
  So that I can see and understand what I am doing in the browser

  Scenario: The empty basket looks as expected
    Given the customer is logged in and has an empty basket
    When the customer opens the basket
    Then the empty basket matches the visual snapshot

  Scenario: The basket with products looks as expected
    Given the customer is logged in and has an empty basket
    And the customer has added these featured products to the basket:
      | product                 | quantity |
      | Skinsheen Bronzer Stick | 3        |
      | Benefit Bella Bamba     | 2        |
    When the customer opens the basket
    Then the basket product list matches the visual snapshot
    And the basket totals match the visual snapshot

  Scenario: The checkout confirmation looks as expected
    Given the customer is logged in and has an empty basket
    And the customer has added these featured products to the basket:
      | product                 | quantity |
      | Skinsheen Bronzer Stick | 3        |
      | Benefit Bella Bamba     | 2        |
    When the customer opens the basket
    And the customer proceeds to checkout
    Then the checkout shipping details match the visual snapshot
    And the checkout payment details match the visual snapshot
    And the checkout product list matches the visual snapshot
    And the checkout totals match the visual snapshot
    And the order summary matches the visual snapshot

  Scenario: The order success page looks as expected
    Given the customer is logged in and has an empty basket
    And the customer has added these featured products to the basket:
      | product                 | quantity |
      | Skinsheen Bronzer Stick | 1        |
    When the customer opens the basket
    And the customer proceeds to checkout
    And the customer confirms the order
    Then the order success page matches the visual snapshot
