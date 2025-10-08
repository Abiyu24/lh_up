from odoo import fields, models

class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    responsible_manager_id = fields.Many2one('res.users', string='Responsible Manager',
                                             help='Manager who approves warehouse operations.')
    enable_manager_approval = fields.Boolean(string='Enable Manager Approval',
                                             help='Activate approval workflow for operations.')