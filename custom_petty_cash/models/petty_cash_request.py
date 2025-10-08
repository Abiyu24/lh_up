from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class PettyCashRequest(models.Model):
    _name = 'petty.cash.request'
    _description = 'Petty Cash Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # For emails/notifications
    _order = 'create_date desc'
    


    name = fields.Char(string='Reference', required=True, default=lambda self: _('New'), copy=False)
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, default=lambda self: self.env.user.employee_id)
    supervisor_id = fields.Many2one('hr.employee', string='Supervisor', related='employee_id.parent_id', store=True)
    amount = fields.Float(string='Requested Amount', required=True)
    purpose = fields.Text(string='Purpose', required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted to Supervisor'),
        ('verified', 'Verified by Finance'),
        ('approved', 'Approved by CEO'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ], default='draft', tracking=True)
    balance_remaining = fields.Float(string='Remaining Balance', compute='_compute_balance', store=True)
    due_balance = fields.Float(string='Due Balance', compute='_compute_due')
    journal_entry_id = fields.Many2one('account.move', string='Journal Entry')

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('petty.cash.request') or _('New')
        return super().create(vals)

    def _compute_balance(self):
        for rec in self:
            expenses = self.env['petty.cash.expense'].search([('request_id', '=', rec.id)])
            total_exp = sum(expenses.mapped('amount'))
            rec.balance_remaining = rec.amount - total_exp

    def _compute_due(self):
        for rec in self:
            rec.due_balance = rec.balance_remaining - sum(self.env['account.payment'].search([('request_id', '=', rec.id)]).mapped('amount'))

    # Workflow Actions
    def action_submit(self):
        self.state = 'submitted'
        self.activity_schedule('mail.mail_activity_data_todo', user_id=self.supervisor_id.user_id.id)

    def action_approve_supervisor(self):
        if self.env.user.employee_id != self.supervisor_id:
            raise ValidationError(_("Only supervisor can approve."))
        self.state = 'verified'
        # Notify Finance (add email template here)

    def action_verify_finance(self):
        if not self.env.user.has_group('account.group_account_manager'):
            raise ValidationError(_("Only Finance Manager can verify."))
        self.state = 'approved'
        # Allocate: Create journal entry
        self._create_journal_entry()

    def action_approve_ceo(self):
        if not self.env.user.has_group('base.group_system'):  # CEO as admin
            raise ValidationError(_("Only CEO can approve."))
        self.state = 'paid'
        # Trigger payment

    def _create_journal_entry(self):
        move = self.env['account.move'].create({
            'move_type': 'entry',
            'journal_id': self.env['account.journal'].search([('type', '=', 'cash')], limit=1).id,  # Petty Cash Journal
            'line_ids': [(0, 0, {
                'account_id': self.env['account.account'].search([('code', '=', '101000')], limit=1).id,  # Cash Account
                'debit': self.amount,
                'credit': 0,
            }), (0, 0, {
                'account_id': self.env['account.account'].search([('code', '=', '200000')], limit=1).id,  # Payable
                'debit': 0,
                'credit': self.amount,
            })],
            'ref': self.name,
        })
        self.journal_entry_id = move.id
        move.action_post()  # Post entry

    def action_cancel(self):
        # Logic to cancel the petty cash request
        self.write({'state': 'cancel'})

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

class AccountPayment(models.Model):
    _inherit = 'account.payment'

    request_id = fields.Many2one('petty.cash.request', string='Petty Cash Request')