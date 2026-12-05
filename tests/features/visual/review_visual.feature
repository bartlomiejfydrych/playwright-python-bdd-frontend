@visual
Feature: Visual appearance of the product reviews

  As a customer
  I want the review form and its CAPTCHA error to look correct
  So that I can see and understand what I am doing in the browser

  Scenario: The Reviews tab looks as expected
    Given the user is on the page of the product "Skinsheen Bronzer Stick"
    When the user opens the reviews tab
    Then the empty review form matches the visual snapshot

  Scenario: The CAPTCHA error after an empty submit looks as expected
    Given the user is on the page of the product "Skinsheen Bronzer Stick"
    When the user opens the reviews tab
    And the user submits the review form
    Then the review error alert matches the visual snapshot

  Scenario: The review form with a wrong CAPTCHA code looks as expected
    Given the user is on the page of the product "Skinsheen Bronzer Stick"
    When the user opens the reviews tab
    And the user fills in the review form with name "Test User", rating 5, text "This is a long enough review text for the validation." and CAPTCHA code "xxxxx"
    And the user submits the review form
    Then the review form with the CAPTCHA error matches the visual snapshot
