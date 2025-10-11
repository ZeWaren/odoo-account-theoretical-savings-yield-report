{
    'name': 'Theoretical savings yield',
    'version': '18.0.1.0.0',
    'category': 'Accounting/Accounting',
    'summary': 'Calculate the yield an account would have had over time if it had been invested',
    'description': """
        This module calculates the theoretical savings yield of an account, had it been invested over time.
    """,
    'author': 'Erwan Martin',
    'website': 'https://zewaren.net/',
    'depends': ['account_reports'],
    'data': [
        'data/account_report_theoretical_savings_yield.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'account_theoretical_savings_yield/static/src/*',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'Other OSI approved licence',
}
