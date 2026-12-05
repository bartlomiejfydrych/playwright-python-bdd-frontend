@visual
Feature: Visual appearance of the product search

  As a customer
  I want the search results page to look correct
  So that I can see and understand what I am doing in the browser

  Background:
    Given the user opens the home page

  Scenario: The search results for a keyword look as expected
    When the user searches for "Shampoo"
    Then the search criteria match the visual snapshot
    And the search results grid matches the visual snapshot

  Scenario: The search criteria show the selected category
    When the user searches for "Curls to straight Shampoo" in category "Makeup"
    Then the search criteria match the visual snapshot

  Scenario: The page without results looks as expected
    When the user searches for "NonexistentProduct123456"
    Then the no results page matches the visual snapshot
