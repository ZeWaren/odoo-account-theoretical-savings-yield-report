# -*- coding: utf-8 -*-
from datetime import date, timedelta

from odoo.addons.account_reports.tests.common import TestAccountReportsCommon

from odoo import fields
from odoo.tests import tagged


@tagged("standard")
class TestAccountTheoreticalSavingsYieldReport(TestAccountReportsCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Create a couple accounts:
        cls.account_a = cls.env["account.account"].create(
            [{"code": "100001", "name": "A", "account_type": "asset_cash"}]
        )
        cls.account_b = cls.env["account.account"].create(
            [{"code": "100002", "name": "B", "account_type": "asset_cash"}]
        )
        # Get a reference to the report we'll test here:
        cls.report = cls.env.ref(
            "account_theoretical_savings_yield.account_report_theoretical_savings_yield"
        )

    def test_savings_calculation_on_a_stale_account(self):
        journal_id = self.company_data["default_journal_misc"].id

        # Add something to the account in 2019:
        some_move = self.env["account.move"].create(
            {
                "move_type": "entry",
                "date": date(2019, 2, 2),
                "journal_id": journal_id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "debit": 10000.0,
                            "credit": 0.0,
                            "name": "2019-02-02_1",
                            "account_id": self.account_a.id,
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "debit": 0.0,
                            "credit": 10000.0,
                            "name": "2019-02-02_2",
                            "account_id": self.account_b.id,
                        },
                    ),
                ],
            }
        )
        some_move.action_post()

        # 5.5% of interests calculated and collected every year:
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2030-01-01"),
            default_options={
                "account_ids": [self.account_a.id],
                "interest_frequency": "yearly",
                "interest_collection_frequency": "yearly",
                "interest_rate": 5.5,
                "accounts_are_negative": False,
            },
        )
        lines = self.report._get_lines(options)
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2021-01-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa0550.00",
                    "$\xa0550.00",
                    "$\xa00.00",
                ],
                [
                    "2022-01-01",
                    "$\xa010,000.00",
                    "$\xa010,550.00",
                    "$\xa0580.25",
                    "$\xa0580.25",
                    "$\xa0550.00",
                ],
                [
                    "2023-01-01",
                    "$\xa010,000.00",
                    "$\xa011,130.25",
                    "$\xa0612.16",
                    "$\xa0612.16",
                    "$\xa01,130.25",
                ],
                [
                    "2024-01-01",
                    "$\xa010,000.00",
                    "$\xa011,742.41",
                    "$\xa0645.83",
                    "$\xa0645.83",
                    "$\xa01,742.41",
                ],
                [
                    "2025-01-01",
                    "$\xa010,000.00",
                    "$\xa012,388.24",
                    "$\xa0681.35",
                    "$\xa0681.35",
                    "$\xa02,388.24",
                ],
                [
                    "2026-01-01",
                    "$\xa010,000.00",
                    "$\xa013,069.59",
                    "$\xa0718.83",
                    "$\xa0718.83",
                    "$\xa03,069.59",
                ],
                [
                    "2027-01-01",
                    "$\xa010,000.00",
                    "$\xa013,788.42",
                    "$\xa0758.36",
                    "$\xa0758.36",
                    "$\xa03,788.42",
                ],
                [
                    "2028-01-01",
                    "$\xa010,000.00",
                    "$\xa014,546.78",
                    "$\xa0800.07",
                    "$\xa0800.07",
                    "$\xa04,546.78",
                ],
                [
                    "2029-01-01",
                    "$\xa010,000.00",
                    "$\xa015,346.85",
                    "$\xa0844.08",
                    "$\xa0844.08",
                    "$\xa05,346.85",
                ],
                [
                    "2030-01-01",
                    "$\xa010,000.00",
                    "$\xa016,190.93",
                    "$\xa0890.50",
                    "$\xa0890.50",
                    "$\xa06,190.93",
                ],
                [
                    "2031-01-01",
                    "$\xa010,000.00",
                    "$\xa017,081.43",
                    "$\xa0939.48",
                    "$\xa0939.48",
                    "$\xa07,081.43",
                ],
                ["Total", "", "", "", "", "$\xa07,081.43"],
            ],
            options,
        )

        # 5.5% of interests calculated bimonthly and collected at the end of the year:
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2020-12-31"),
            default_options={
                "account_ids": [self.account_a.id],
                "interest_frequency": "bimonthly",
                "interest_collection_frequency": "yearly",
                "interest_rate": 5.5,
                "accounts_are_negative": False,
            },
        )
        lines = self.report._get_lines(options)
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2020-01-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa022.92",
                    "$\xa00.00",
                ],
                [
                    "2020-02-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa045.84",
                    "$\xa00.00",
                ],
                [
                    "2020-02-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa068.76",
                    "$\xa00.00",
                ],
                [
                    "2020-03-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa091.68",
                    "$\xa00.00",
                ],
                [
                    "2020-03-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0114.60",
                    "$\xa00.00",
                ],
                [
                    "2020-04-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0137.52",
                    "$\xa00.00",
                ],
                [
                    "2020-04-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0160.44",
                    "$\xa00.00",
                ],
                [
                    "2020-05-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0183.36",
                    "$\xa00.00",
                ],
                [
                    "2020-05-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0206.28",
                    "$\xa00.00",
                ],
                [
                    "2020-06-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0229.20",
                    "$\xa00.00",
                ],
                [
                    "2020-06-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0252.12",
                    "$\xa00.00",
                ],
                [
                    "2020-07-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0275.04",
                    "$\xa00.00",
                ],
                [
                    "2020-07-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0297.96",
                    "$\xa00.00",
                ],
                [
                    "2020-08-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0320.88",
                    "$\xa00.00",
                ],
                [
                    "2020-08-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0343.80",
                    "$\xa00.00",
                ],
                [
                    "2020-09-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0366.72",
                    "$\xa00.00",
                ],
                [
                    "2020-09-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0389.64",
                    "$\xa00.00",
                ],
                [
                    "2020-10-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0412.56",
                    "$\xa00.00",
                ],
                [
                    "2020-10-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0435.48",
                    "$\xa00.00",
                ],
                [
                    "2020-11-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0458.40",
                    "$\xa00.00",
                ],
                [
                    "2020-11-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0481.32",
                    "$\xa00.00",
                ],
                [
                    "2020-12-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0504.24",
                    "$\xa00.00",
                ],
                [
                    "2020-12-16",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa022.92",
                    "$\xa0527.16",
                    "$\xa00.00",
                ],
                [
                    "2021-01-01",
                    "$\xa010,000.00",
                    "$\xa010,527.16",
                    "$\xa024.12",
                    "$\xa024.12",
                    "$\xa0527.16",
                ],
                ["Total", "", "", "", "", "$\xa0527.16"],
            ],
            options,
        )

    def test_savings_calculation_on_a_month(self):
        journal_id = self.company_data["default_journal_misc"].id

        # Save 100 every day for a month:
        date_iter = date(2020, 1, 1)
        while date_iter < date(2020, 1, 31):
            some_move = self.env["account.move"].create(
                {
                    "move_type": "entry",
                    "date": date_iter,
                    "journal_id": journal_id,
                    "line_ids": [
                        (
                            0,
                            0,
                            {
                                "debit": 100.0,
                                "credit": 0.0,
                                "name": f"{date_iter}_1",
                                "account_id": self.account_a.id,
                            },
                        ),
                        (
                            0,
                            0,
                            {
                                "debit": 0.0,
                                "credit": 100.0,
                                "name": f"{date_iter}_2",
                                "account_id": self.account_b.id,
                            },
                        ),
                    ],
                }
            )
            some_move.action_post()
            date_iter += timedelta(days=1)

        # 5.5% of interests calculated and collected every day:
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2020-01-31"),
            default_options={
                "account_ids": [self.account_a.id],
                "interest_frequency": "daily",
                "interest_collection_frequency": "daily",
                "interest_rate": 5.5,
                "accounts_are_negative": False,
            },
        )
        lines = self.report._get_lines(options)
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2020-01-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-01-02",
                    "$\xa0100.00",
                    "$\xa0100.00",
                    "$\xa00.02",
                    "$\xa00.02",
                    "$\xa00.00",
                ],
                [
                    "2020-01-03",
                    "$\xa0200.00",
                    "$\xa0200.02",
                    "$\xa00.03",
                    "$\xa00.03",
                    "$\xa00.02",
                ],
                [
                    "2020-01-04",
                    "$\xa0300.00",
                    "$\xa0300.05",
                    "$\xa00.05",
                    "$\xa00.05",
                    "$\xa00.05",
                ],
                [
                    "2020-01-05",
                    "$\xa0400.00",
                    "$\xa0400.10",
                    "$\xa00.06",
                    "$\xa00.06",
                    "$\xa00.10",
                ],
                [
                    "2020-01-06",
                    "$\xa0500.00",
                    "$\xa0500.16",
                    "$\xa00.08",
                    "$\xa00.08",
                    "$\xa00.16",
                ],
                [
                    "2020-01-07",
                    "$\xa0600.00",
                    "$\xa0600.24",
                    "$\xa00.09",
                    "$\xa00.09",
                    "$\xa00.24",
                ],
                [
                    "2020-01-08",
                    "$\xa0700.00",
                    "$\xa0700.33",
                    "$\xa00.11",
                    "$\xa00.11",
                    "$\xa00.33",
                ],
                [
                    "2020-01-09",
                    "$\xa0800.00",
                    "$\xa0800.44",
                    "$\xa00.12",
                    "$\xa00.12",
                    "$\xa00.44",
                ],
                [
                    "2020-01-10",
                    "$\xa0900.00",
                    "$\xa0900.56",
                    "$\xa00.14",
                    "$\xa00.14",
                    "$\xa00.56",
                ],
                [
                    "2020-01-11",
                    "$\xa01,000.00",
                    "$\xa01,000.70",
                    "$\xa00.15",
                    "$\xa00.15",
                    "$\xa00.70",
                ],
                [
                    "2020-01-12",
                    "$\xa01,100.00",
                    "$\xa01,100.85",
                    "$\xa00.17",
                    "$\xa00.17",
                    "$\xa00.85",
                ],
                [
                    "2020-01-13",
                    "$\xa01,200.00",
                    "$\xa01,201.02",
                    "$\xa00.18",
                    "$\xa00.18",
                    "$\xa01.02",
                ],
                [
                    "2020-01-14",
                    "$\xa01,300.00",
                    "$\xa01,301.20",
                    "$\xa00.20",
                    "$\xa00.20",
                    "$\xa01.20",
                ],
                [
                    "2020-01-15",
                    "$\xa01,400.00",
                    "$\xa01,401.40",
                    "$\xa00.21",
                    "$\xa00.21",
                    "$\xa01.40",
                ],
                [
                    "2020-01-16",
                    "$\xa01,500.00",
                    "$\xa01,501.61",
                    "$\xa00.23",
                    "$\xa00.23",
                    "$\xa01.61",
                ],
                [
                    "2020-01-17",
                    "$\xa01,600.00",
                    "$\xa01,601.84",
                    "$\xa00.24",
                    "$\xa00.24",
                    "$\xa01.84",
                ],
                [
                    "2020-01-18",
                    "$\xa01,700.00",
                    "$\xa01,702.08",
                    "$\xa00.26",
                    "$\xa00.26",
                    "$\xa02.08",
                ],
                [
                    "2020-01-19",
                    "$\xa01,800.00",
                    "$\xa01,802.34",
                    "$\xa00.27",
                    "$\xa00.27",
                    "$\xa02.34",
                ],
                [
                    "2020-01-20",
                    "$\xa01,900.00",
                    "$\xa01,902.61",
                    "$\xa00.29",
                    "$\xa00.29",
                    "$\xa02.61",
                ],
                [
                    "2020-01-21",
                    "$\xa02,000.00",
                    "$\xa02,002.90",
                    "$\xa00.30",
                    "$\xa00.30",
                    "$\xa02.90",
                ],
                [
                    "2020-01-22",
                    "$\xa02,100.00",
                    "$\xa02,103.20",
                    "$\xa00.32",
                    "$\xa00.32",
                    "$\xa03.20",
                ],
                [
                    "2020-01-23",
                    "$\xa02,200.00",
                    "$\xa02,203.52",
                    "$\xa00.33",
                    "$\xa00.33",
                    "$\xa03.52",
                ],
                [
                    "2020-01-24",
                    "$\xa02,300.00",
                    "$\xa02,303.85",
                    "$\xa00.35",
                    "$\xa00.35",
                    "$\xa03.85",
                ],
                [
                    "2020-01-25",
                    "$\xa02,400.00",
                    "$\xa02,404.20",
                    "$\xa00.36",
                    "$\xa00.36",
                    "$\xa04.20",
                ],
                [
                    "2020-01-26",
                    "$\xa02,500.00",
                    "$\xa02,504.56",
                    "$\xa00.38",
                    "$\xa00.38",
                    "$\xa04.56",
                ],
                [
                    "2020-01-27",
                    "$\xa02,600.00",
                    "$\xa02,604.94",
                    "$\xa00.39",
                    "$\xa00.39",
                    "$\xa04.94",
                ],
                [
                    "2020-01-28",
                    "$\xa02,700.00",
                    "$\xa02,705.33",
                    "$\xa00.41",
                    "$\xa00.41",
                    "$\xa05.33",
                ],
                [
                    "2020-01-29",
                    "$\xa02,800.00",
                    "$\xa02,805.74",
                    "$\xa00.42",
                    "$\xa00.42",
                    "$\xa05.74",
                ],
                [
                    "2020-01-30",
                    "$\xa02,900.00",
                    "$\xa02,906.16",
                    "$\xa00.44",
                    "$\xa00.44",
                    "$\xa06.16",
                ],
                [
                    "2020-01-31",
                    "$\xa03,000.00",
                    "$\xa03,006.60",
                    "$\xa00.45",
                    "$\xa00.45",
                    "$\xa06.60",
                ],
                [
                    "2020-02-01",
                    "$\xa03,000.00",
                    "$\xa03,007.05",
                    "$\xa00.45",
                    "$\xa00.45",
                    "$\xa07.05",
                ],
                ["Total", "", "", "", "", "$\xa07.05"],
            ],
            options,
        )

        # 10% of interests calculated every week and collected at the end of the month:
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2020-01-31"),
            default_options={
                "account_ids": [self.account_a.id],
                "interest_frequency": "weekly",
                "interest_collection_frequency": "monthly",
                "interest_rate": 10,
                "accounts_are_negative": False,
            },
        )
        lines = self.report._get_lines(options)
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2020-01-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-01-08",
                    "$\xa0700.00",
                    "$\xa0700.00",
                    "$\xa01.35",
                    "$\xa01.35",
                    "$\xa00.00",
                ],
                [
                    "2020-01-15",
                    "$\xa01,400.00",
                    "$\xa01,400.00",
                    "$\xa02.69",
                    "$\xa04.04",
                    "$\xa00.00",
                ],
                [
                    "2020-01-22",
                    "$\xa02,100.00",
                    "$\xa02,100.00",
                    "$\xa04.04",
                    "$\xa08.08",
                    "$\xa00.00",
                ],
                [
                    "2020-01-29",
                    "$\xa02,800.00",
                    "$\xa02,800.00",
                    "$\xa05.38",
                    "$\xa013.46",
                    "$\xa00.00",
                ],
                [
                    "2020-02-05",
                    "$\xa03,000.00",
                    "$\xa03,013.46",
                    "$\xa05.80",
                    "$\xa05.80",
                    "$\xa013.46",
                ],
                ["Total", "", "", "", "", "$\xa013.46"],
            ],
            options,
        )

    def test_inverting_the_balance(self):
        journal_id = self.company_data["default_journal_misc"].id

        # Add something to the account in 2019:
        some_move = self.env["account.move"].create(
            {
                "move_type": "entry",
                "date": date(2019, 2, 2),
                "journal_id": journal_id,
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "debit": 10000.0,
                            "credit": 0.0,
                            "name": "2019-02-02_1",
                            "account_id": self.account_a.id,
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "debit": 0.0,
                            "credit": 10000.0,
                            "name": "2019-02-02_2",
                            "account_id": self.account_b.id,
                        },
                    ),
                ],
            }
        )
        some_move.action_post()

        # Make the report while the account balance is always negative:
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2022-01-01"),
            default_options={
                "account_ids": [self.account_b.id],
                "interest_frequency": "monthly",
                "interest_collection_frequency": "yearly",
                "interest_rate": 5.5,
                "accounts_are_negative": False,
            },
        )
        lines = self.report._get_lines(options)
        # The value of the base account stays negative, so no interests are ever calculated:
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2020-02-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-03-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-04-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-05-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-06-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-07-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-08-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-09-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-10-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-11-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-12-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-01-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-02-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-03-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-04-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-05-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-06-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-07-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-08-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-09-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-10-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-11-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-12-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2022-01-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2022-02-01",
                    "$\xa0-10,000.00",
                    "$\xa0-10,000.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                ["Total", "", "", "", "", "$\xa00.00"],
            ],
            options,
        )

        # Make the report while the account balance is always negative, but invert the balance
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2022-01-01"),
            default_options={
                "account_ids": [self.account_b.id],
                "interest_frequency": "monthly",
                "interest_collection_frequency": "yearly",
                "interest_rate": 5.5,
                "accounts_are_negative": True,  # We're testing this flag here.
            },
        )
        lines = self.report._get_lines(options)
        # The balance of the base account has been inverted, and interests are calculated:
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2020-02-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa045.83",
                    "$\xa00.00",
                ],
                [
                    "2020-03-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa091.66",
                    "$\xa00.00",
                ],
                [
                    "2020-04-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0137.49",
                    "$\xa00.00",
                ],
                [
                    "2020-05-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0183.32",
                    "$\xa00.00",
                ],
                [
                    "2020-06-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0229.15",
                    "$\xa00.00",
                ],
                [
                    "2020-07-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0274.98",
                    "$\xa00.00",
                ],
                [
                    "2020-08-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0320.81",
                    "$\xa00.00",
                ],
                [
                    "2020-09-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0366.64",
                    "$\xa00.00",
                ],
                [
                    "2020-10-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0412.47",
                    "$\xa00.00",
                ],
                [
                    "2020-11-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0458.30",
                    "$\xa00.00",
                ],
                [
                    "2020-12-01",
                    "$\xa010,000.00",
                    "$\xa010,000.00",
                    "$\xa045.83",
                    "$\xa0504.13",
                    "$\xa00.00",
                ],
                [
                    "2021-01-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa048.14",
                    "$\xa0504.13",
                ],
                [
                    "2021-02-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa096.28",
                    "$\xa0504.13",
                ],
                [
                    "2021-03-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0144.42",
                    "$\xa0504.13",
                ],
                [
                    "2021-04-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0192.56",
                    "$\xa0504.13",
                ],
                [
                    "2021-05-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0240.70",
                    "$\xa0504.13",
                ],
                [
                    "2021-06-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0288.84",
                    "$\xa0504.13",
                ],
                [
                    "2021-07-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0336.98",
                    "$\xa0504.13",
                ],
                [
                    "2021-08-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0385.12",
                    "$\xa0504.13",
                ],
                [
                    "2021-09-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0433.26",
                    "$\xa0504.13",
                ],
                [
                    "2021-10-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0481.40",
                    "$\xa0504.13",
                ],
                [
                    "2021-11-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0529.54",
                    "$\xa0504.13",
                ],
                [
                    "2021-12-01",
                    "$\xa010,000.00",
                    "$\xa010,504.13",
                    "$\xa048.14",
                    "$\xa0577.68",
                    "$\xa0504.13",
                ],
                [
                    "2022-01-01",
                    "$\xa010,000.00",
                    "$\xa011,081.81",
                    "$\xa050.79",
                    "$\xa050.79",
                    "$\xa01,081.81",
                ],
                [
                    "2022-02-01",
                    "$\xa010,000.00",
                    "$\xa011,081.81",
                    "$\xa050.79",
                    "$\xa0101.58",
                    "$\xa01,081.81",
                ],
                ["Total", "", "", "", "", "$\xa01,081.81"],
            ],
            options,
        )

    def test_account_has_no_moves(self):
        # Check that we don't crash the account doesn't have any moves:
        account_c = self.env["account.account"].create(
            [{"code": "100453", "name": "C", "account_type": "asset_cash"}]
        )

        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2020-12-31"),
            default_options={
                "account_ids": [account_c.id],
                "interest_frequency": "monthly",
                "interest_collection_frequency": "monthly",
                "interest_rate": 5.5,
                "accounts_are_negative": False,
            },
        )
        lines = self.report._get_lines(options)
        # No moves in the account: 0s everywhere:
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [
                [
                    "2020-02-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-03-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-04-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-05-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-06-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-07-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-08-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-09-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-10-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-11-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2020-12-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                [
                    "2021-01-01",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                    "$\xa00.00",
                ],
                ["Total", "", "", "", "", "$\xa00.00"],
            ],
            options,
        )

    def test_no_account_provided(self):
        # Check that if no account is provided, we don't return any line, but have a warning instead:
        options = self._generate_options(
            self.report,
            fields.Date.from_string("2020-01-01"),
            fields.Date.from_string("2020-01-31"),
            default_options={
                "account_ids": [],
                "interest_frequency": "daily",
                "interest_collection_frequency": "daily",
                "interest_rate": 5.5,
                "accounts_are_negative": False,
            },
        )
        warnings = {}
        lines = self.report._get_lines(options, warnings=warnings)
        self.assertLinesValues(
            lines,
            [0, 1, 2, 3, 4, 5],
            [],
            options,
        )
        self.assertEqual(len(warnings), 1)
        self.assertTrue(
            "account_theoretical_savings_yield.no_account_selected" in warnings
        )
