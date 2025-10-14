# Odoo Account Theoretical Savings Yield

## Introduction

This Odoo module helps you understand the opportunity cost of your spending by calculating theoretical investment
returns. It answers questions like:

Examples:
- *"I've spent €300 monthly on restaurants for 5 years. How much would I have with 4% interest instead?"*
- *"How does my monthly rental property investment compare to a 3.5% savings account?"*

This Odoo module gets the balance of a specific account period by period and calculates cumulated compound interests.

![Simulating how many interests the bank account would have yield](doc/screenshots/calculating-fictional-interests-on-the-bank-account.png "Simulating how many interests the bank account would have yield")

## Installation

Install the module as you'd install any other module:
  
  * Copy the module in your `addons` directory.
  * Follow the documentation: (Odoo Documentation -> User Docs -> General settings -> Apps and modules: https://www.odoo.com/documentation/19.0/applications/general/apps_modules.html)

![The module in the app list](doc/screenshots/odoo-module-in-app-list.png "The module in the app list")

## Usage

### Accessing the Report

Navigate to: **Accounting → Reporting → Account Theoretical Yield**.

Direct URL: `/odoo/account-theoretical-yield`.

### Usage

Choose one or more accounts to analyze. Multiple accounts will have their balances combined.

Then you need to choose the interest calculation frequency (how often do we look at the balance of the account to 
calculate interests), and the interest collection frequency (how often the calculated interests are added to your
account).

Finally, you need to set the interest rate.

Typical example: your bank calculates your interests twice per month, and gives them to you at the end of the year.

### Colums

**Date**: date when we're going to calculate and collect interests.

**Real balance**: The real balance of the account, in the Odoo database.

**Virtual balance**: This is the sum of the real balance and the cumulated collected interests.

**Period interests**: Interest calculated for the period, from the virtual balance.

**Pending interests**: Sum of interest that were calculated but not collected yet. Once collected, they're added to the
virtual account balance.

**Cumulated interests**: Total sum of the interest collected and added to the virtual account. This is how much you'd
have gained if you had invested the money in column "real balance".

### Filters

#### Accounts

![The account filter](doc/screenshots/filter-accounts.png "The account filter")

Filter "Account" allows you to set the accounts from which the base balance is taken.

If the account balance is always negative (example: expense account), option **Invert account balances** allows
you to convert it to positive, so that interests can be calculated.

#### Interest calculation frequency

![The interest calculation frequency filter](doc/screenshots/filter-interest-calculation.png "The interest calculation frequency filter")

Filter "Interest calculation" allows you to choose how often the virtual balance of your account is checked in order
to generate interests.

Values: daily, weekly, bimonthly (on the 1st and 16th of the month), monthly (1st of the month), and yearly (01/01).

#### Interest collection frequency

![The interest collection frequency filter](doc/screenshots/filter-interest-collection.png "The interest collection frequency filter")

Filter "Interest collection" allows you to choose how often the calculated interests are added to your account. Once
they're added, they can generate more interest.

Values: daily, weekly, bimonthly (on the 1st and 16th of the month), monthly (1st of the month), and yearly (01/01).

#### Interest rate

![The interest rate filter](doc/screenshots/filter-interest.png "The interest rate filter")

Filter "Interest" allows you to set the yearly interest rate.

## Development

### Tests

Please refer to the official documentation on how to run tests (Odoo Documentation -> Developer -> Reference -> Server framework -> Testing Odoo: https://www.odoo.com/documentation/master/developer/reference/backend/testing.html#running-tests).

As a reminder, you can run all the tests of the module using parameter `--test-tags`: 

    odoo-bin --test-tags=/account_theoretical_savings_yield.test_account_has_no_moves

### Code checks

Install the development requirements:

    pip install -r requirements-dev.txt

Run black to check the syntax:

    black --check .

Run mypy to check the types:

    mypy .

Run flake8 to check the style

    flake8 --config .flake8 models/account_theoretical_savings_yield_report.py

## License

This project is licensed under the MIT license.
