from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class PettyCashExpense(models.Model):
    _name = 'petty.cash.expense'
    _description = 'Petty Cash Expense'

    request_id = fields.Many2one('petty.cash.request', string='Request', required=True)
    employee_id = fields.Many2one(related='request_id.employee_id')
    amount = fields.Float(required=True)
    description = fields.Text(required=True)
    date = fields.Date(default=fields.Date.today)
    receipt = fields.Binary(string='Receipt')
    state = fields.Selection([('draft', 'Draft'), ('approved', 'Approved')], default='draft')

    def action_approve(self):
        self.state = 'approved'
        # Reconcile with journal if needed