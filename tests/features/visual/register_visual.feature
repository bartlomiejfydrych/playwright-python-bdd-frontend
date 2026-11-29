@visual
Feature: Visual appearance of the registration page

  As a new customer
  I want the registration page to look correct
  So that I can see and understand what I am doing in the browser

  Scenario: The registration form looks as expected
    Given the registration page is open
    Then the registration form matches the visual snapshot

  Scenario: The filled registration form looks as expected
    Given the registration page is open
    When the customer fills in the whole registration form with fixed data
    Then the registration form matches the visual snapshot

  Scenario: The validation errors look as expected
    Given the registration page is open
    When the customer accepts the privacy policy
    And the customer submits the registration form
    Then the validation errors alert matches the visual snapshot
    And the registration form with the validation errors matches the visual snapshot

  Scenario: The privacy policy error looks as expected
    Given the registration page is open
    When the customer fills in the whole registration form with fixed data
    And the customer clears the privacy policy consent
    And the customer submits the registration form
    Then the privacy policy error alert matches the visual snapshot

  Scenario: The account created page looks as expected
    Given the registration page is open
    When the customer fills in the required fields with fixed names and a unique e-mail and login name
    And the customer accepts the privacy policy
    And the customer submits the registration form
    Then the account created page matches the visual snapshot