{
    'name': "Custom Scrap Approval Workflow",
    'summary': "Adds an approval process to scrap orders in Odoo Community",
    'description': """
        This module adds a confirmation and approval process for scrap orders before validation.
        Features:
        - Confirm scrap order from draft state
        - Approve scrap order from confirm state
        - Validate scrap order from approved state
        - Reject option with reason
        - Restrict approval to authorized users
    """,
    'author': "Your Name",
    'website': "Your Website",
    'category': 'Inventory',
    'version': '16.0.1.0.0',
    'depends': ['stock', 'mrp', 'mail'],
    'data': [
        'security/scrap_approval_security.xml',
        'security/ir.model.access.csv',
        'views/stock_scrap_views.xml',
    ],
    'installable': True,
    'application': False,
}