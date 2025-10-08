{
    'name': 'Warehouse Approval Workflow',
    'version': '1.0',
    'summary': 'Adds approval workflow to warehouse operations',
    'description': """Long description here...""",  # Paste the module description
    'author': 'Your Name',
    'category': 'Warehouse',
    'depends': ['stock'],  # Depends on stock module
    'data': [
        'security/ir.model.access.csv',
        'views/stock_warehouse_views.xml',
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}