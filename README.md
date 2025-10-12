# Odoo Account Theoretical Savings Yield

## Introduction

Have you ever wondered how much money you'd have if instead of spending money on something, you invested it into a
savings account?

Examples:
- I've spent 300€ in restaurants every month for the last 5 years. How much would have instead if I saved that money monthly on a savings account with 4% interest?
- I'm paying loan instalments every month for a house I'm renting to someone. How profitable is my investment compared to saving the same amount of capital money with 3.5% interest?

This Odoo module gets the balance of a specific account period by period and calculates cumulated compound interests.

![Simulating how many interests the bank account would have yield](doc/screenshots/calculating-fictional-interests-on-the-bank-account.png "Simulating how many interests the bank account would have yield")

## Installation

Install the module as you'd install any other module:
  
  * Copy the module in your `addons` directory.
  * Follow the documentation: (Odoo Documentation -> User Docs -> General settings -> Apps and modules: https://www.odoo.com/documentation/19.0/applications/general/apps_modules.html)

![The module in the app list](doc/screenshots/odoo-module-in-app-list.png "The module in the app list")

## Usage

### Location

Once the module is installed, a new report is added to the reporting menu: **Account theoretical yield**.

The URL path to it is: `/odoo/account-theoretical-yield`.

### Usage

You first need to select one or more accounts in the filters. If you select multiple accounts, their balance will be
added together.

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
