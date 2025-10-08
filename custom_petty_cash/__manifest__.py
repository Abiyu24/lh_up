{
    'name': 'Custom Petty Cash Management',
    'version': '16.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Manage Petty Cash Requests, Expenses, Approvals, and Balances',
    'description': """
        Custom module for Petty Cash:
        - Requests and Expenses
        - Multi-level Workflow
        - Dashboard and PDF Reports
        - Journal Entries and Reconciliation
    """,
    'author': 'Your Name',
    'depends': ['hr_expense', 'account', 'hr', 'custom_purchase_order'],  # Core deps
    'data': [
        'security/petty_cash_security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'views/petty_cash_request_views.xml',
        #'views/petty_cash_dashboard.xml',
        'views/reports.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
}