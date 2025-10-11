### Checks

Install the development requirements:

    pip install -r requirements-dev.txt

Run black to check the syntax:

    black --check .

Run mypy to check the types:

    mypy .

Run flake8 to check the style

    flake8 --config .flake8 models/account_theoretical_savings_yield_report.py
