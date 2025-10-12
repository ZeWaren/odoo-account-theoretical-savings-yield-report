from odoo import models
from dataclasses import dataclass
from datetime import date, timedelta, datetime
from calendar import monthrange
from typing import Generator

from odoo.addons.account.models.account_move_line import AccountMoveLine


@dataclass
class SavingsYieldReportEntry:
    """
    Represent a single entry in the theoretical savings yield report.
    """

    date: date
    real_balance: float
    virtual_balance: float
    date_interests: float
    pending_interests: float
    cumulated_interests: float


class PeriodIterator(object):
    """
    Base class for period iterators.
    """

    percentage_of_year = 1.0

    def __init__(self, start_date: date, end_date: date):
        self.start_date = start_date
        self.end_date = end_date

    def __iter__(self):
        raise NotImplementedError


class PeriodIteratorDaily(PeriodIterator):
    """
    Period iterator for daily periods.
    """

    percentage_of_year = 1 / 365

    def __iter__(self):
        # Iterate day by day between the start and the end:
        delta = timedelta(days=1)
        while self.start_date <= self.end_date:
            yield self.start_date
            self.start_date += delta
        yield self.start_date


class PeriodIteratorWeekly(PeriodIterator):
    """
    Period iterator for weekly periods.
    """

    percentage_of_year = 1 / 52

    def __iter__(self):
        # Iterate by adding 7 days until we reach the end date:
        for n in range(int((self.end_date - self.start_date).days / 7) + 1):
            yield self.start_date + timedelta(n * 7)
        yield self.start_date + timedelta((n + 1) * 7)


class PeriodIteratorBiMonthly(PeriodIterator):
    """
    Period iterator for bimonthly (twice a month) periods.
    1st of the month, then 16th of the month.
    """

    percentage_of_year = 1 / 12 / 2

    def __iter__(self):
        # Start at the beginning of the first month:
        self.iter_date = self.start_date.replace(day=1)

        yield self.iter_date.replace(day=16)
        while self.iter_date <= self.end_date:
            # Get the next month by adding the correct number of days:
            days_in_month = monthrange(self.iter_date.year, self.iter_date.month)[1]
            self.iter_date += timedelta(days=days_in_month)

            # Yield the 1st and the 16th of the month:
            yield self.iter_date
            if self.iter_date <= self.end_date:
                yield self.iter_date.replace(day=16)


class PeriodIteratorMonthly(PeriodIterator):
    """
    Period iterator for monthly periods.
    """

    percentage_of_year = 1 / 12

    def __iter__(self):
        # Start at the beginning of the first month:
        self.iter_date = self.start_date.replace(day=1)
        while self.iter_date <= self.end_date:
            # Get the next month by adding the correct number of days:
            days_in_month = monthrange(self.iter_date.year, self.iter_date.month)[1]
            self.iter_date += timedelta(days=days_in_month)
            yield self.iter_date


class PeriodIteratorYearly(PeriodIterator):
    """
    Period iterator for yearly periods.
    """

    percentage_of_year = 1.0

    def __iter__(self):
        # Get the 1st day of the year:
        self.iter_date = self.start_date.replace(month=1, day=1)
        while self.iter_date <= self.end_date:
            # Get the next year by adding 1 to the year:
            self.iter_date = self.iter_date.replace(year=self.iter_date.year + 1)
            yield self.iter_date


class TheoreticalSavingsYieldReportHandler(models.AbstractModel):
    _name = "account.theoretical_savings_yield.report.handler"
    _inherit = "account.report.custom.handler"
    _description = (
        "Handler to report the theoretical yield of an account had it been invested"
    )

    def _get_custom_display_config(self):
        return {
            "templates": {
                "AccountReportFilters": "account_theoretical_savings_yield.ReportsFiltersCustomizable",
            },
        }

    def _custom_options_initializer(self, report, options, previous_options):
        super()._custom_options_initializer(
            report, options, previous_options=previous_options
        )

        # Set the options default values:
        options["interest_frequency"] = (
            previous_options.get("interest_frequency") or "bimonthly"
        )
        options["interest_collection_frequency"] = (
            previous_options.get("interest_collection_frequency") or "yearly"
        )
        options["interest_rate"] = previous_options.get("interest_rate") or 3.5
        options["account_ids"] = previous_options.get("account_ids") or []
        options["accounts_are_negative"] = (
            previous_options.get("accounts_are_negative") or False
        )

    def _dynamic_lines_generator(
        self, report, options, all_column_groups_expression_totals, warnings=None
    ):
        lines = []

        # Get the options:
        date_from = datetime.strptime(
            options.get("date", {}).get("date_from"), "%Y-%m-%d"
        ).date()
        date_to = datetime.strptime(
            options.get("date", {}).get("date_to"), "%Y-%m-%d"
        ).date()
        account_ids = options.get("account_ids")
        if len(account_ids) == 0:
            warnings["account_theoretical_savings_yield.no_account_selected"] = {}
            return lines
        yearly_interest_rate = options["interest_rate"] / 100
        interest_frequency = options["interest_frequency"]
        interest_collection_frequency = options["interest_collection_frequency"]
        accounts_are_negative = options["accounts_are_negative"]

        # Calculate the lines and columns of the report:
        report_data = list(
            self._generate_yield_report_data(
                date_from,
                date_to,
                account_ids,
                yearly_interest_rate,
                interest_frequency,
                interest_collection_frequency,
                accounts_are_negative=accounts_are_negative,
            )
        )

        # Add the lines to the report:
        for item in report_data:
            lines.append((0, self._get_report_line(report, options, item)))

        # Add a total line:
        lines.append((0, self._get_total_line(report, options, report_data)))

        return lines

    def get_account_moves(self, account_ids, date_to, company_id=None):
        """
        Get the moves for the given accounts up to a date.
        """
        if not company_id:
            company_id = self.env.company.id

        domain = [
            ("account_id", "in", account_ids),
            ("parent_state", "=", "posted"),  # Only posted entries
            ("date", "<=", date_to),
            ("company_id", "=", company_id),
        ]

        move_lines = self.env["account.move.line"].search(domain)
        return move_lines

    def get_account_balance_at_date(self, account_moves: AccountMoveLine, date: date):
        """
        Get the balance of the account at a given date, from all its moves.
        """
        # Only keep the moves up to our date:
        account_moves_at_date = account_moves.filtered(lambda x: x.date < date)

        # Calculate the balance by summing debits and credits:
        total_debit = sum(account_moves_at_date.mapped("debit"))
        total_credit = sum(account_moves_at_date.mapped("credit"))
        balance = total_debit - total_credit
        return balance

    def get_period_iterator(
        self, frequency: str, start_date: date, end_date: date
    ) -> PeriodIterator:
        """
        Get the period iterator for the given frequency and dates.
        """
        if frequency == "daily":
            return PeriodIteratorDaily(start_date, end_date)
        elif frequency == "weekly":
            return PeriodIteratorWeekly(start_date, end_date)
        elif frequency == "bimonthly":
            return PeriodIteratorBiMonthly(start_date, end_date)
        elif frequency == "monthly":
            return PeriodIteratorMonthly(start_date, end_date)
        elif frequency == "yearly":
            return PeriodIteratorYearly(start_date, end_date)
        else:
            raise ValueError(f"Invalid interest frequency: {frequency}")

    def _generate_yield_report_data(
        self,
        date_from: date,
        date_to: date,
        account_ids: list[int],
        yearly_interest_rate: float,
        interest_frequency: str,
        interest_collection_frequency: str,
        accounts_are_negative: bool = False,
    ) -> Generator[SavingsYieldReportEntry, None, None]:
        # Get the moves up to the end date:
        account_moves = self.get_account_moves(account_ids, date_to)

        # Get the interest calculation period iterator: each iteration is a time when we calculate interests:
        period_iterator = self.get_period_iterator(
            interest_frequency, date_from, date_to
        )

        # Get the interest collection period iterator: each iteration is when we collect the pending interests and
        # add them to the account:
        interest_collection_period_iterator = self.get_period_iterator(
            interest_collection_frequency,
            date_from,
            date_to.replace(year=date_to.year + 1),
        ).__iter__()

        cumulated_interests = 0
        pending_interests = 0
        next_interest_collection_date = next(interest_collection_period_iterator)
        for interest_date in period_iterator:
            # Get the real balance of the account:
            real_balance = self.get_account_balance_at_date(
                account_moves, interest_date
            )
            if accounts_are_negative:
                real_balance *= -1

            # If we reached the next collection date, collect the interests:
            if interest_date >= next_interest_collection_date:
                cumulated_interests += pending_interests
                pending_interests = 0
                next_interest_collection_date = next(
                    interest_collection_period_iterator
                )

            # The virtual balance is the real balance + the cumulated interests:
            virtual_balance = real_balance + cumulated_interests

            # Calculate the interests from the virtual balance and add them to the pending interests:
            if virtual_balance > 0:
                date_interests = round(
                    virtual_balance
                    * yearly_interest_rate
                    * period_iterator.percentage_of_year,
                    2,
                )
            else:
                date_interests = 0.0
            pending_interests += date_interests

            yield SavingsYieldReportEntry(
                date=interest_date,
                real_balance=real_balance,
                virtual_balance=virtual_balance,
                date_interests=date_interests,
                pending_interests=pending_interests,
                cumulated_interests=cumulated_interests,
            )

    def _get_report_line(self, report, options, item):
        """
        Create a single report line from the data item.
        """
        return {
            "id": report._get_generic_line_id(None, None, markup=item.date),
            "name": f"{item.date}",
            "level": 2,
            "columns": [
                report._build_column_dict(
                    item.real_balance, options["columns"][0], options=options
                ),
                report._build_column_dict(
                    item.virtual_balance, options["columns"][1], options=options
                ),
                report._build_column_dict(
                    item.date_interests, options["columns"][2], options=options
                ),
                report._build_column_dict(
                    item.pending_interests, options["columns"][3], options=options
                ),
                report._build_column_dict(
                    item.cumulated_interests, options["columns"][4], options=options
                ),
            ],
            "unfoldable": False,
            "unfolded": False,
        }

    def _get_total_line(self, report, options, report_data):
        """
        Create a total/summary line for the report.
        """
        cumulated_interests = (
            report_data[-1].cumulated_interests if len(report_data) else ""
        )

        return {
            "id": report._get_generic_line_id(None, None, markup="total"),
            "name": "Total",
            "level": 1,
            "columns": [
                {"name": ""},
                {"name": ""},
                {"name": ""},
                {"name": ""},
                {
                    "name": report.format_value(
                        options,
                        cumulated_interests,
                        figure_type="monetary",
                    )
                },
            ],
            "unfoldable": False,
            "unfolded": False,
            "class": "total",
        }
