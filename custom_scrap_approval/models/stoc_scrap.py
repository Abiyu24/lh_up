from odoo import models, fields, api, _
from odoo.exceptions import UserError

class StockScrap(models.Model):
    _inherit = 'stock.scrap'

    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('finance_approved', 'Finance Approved'),
        ('ceo_approved', 'Ceo Approved'),
        ('done', 'Done'),
        ('rejected', 'Rejected'),
    ], string='Status', default='draft', readonly=True, copy=False)

    reject_reason = fields.Text(string='Reject Reason', readonly=True)

    def action_confirm(self):
        """Confirm the scrap order, moving it from Draft to Confirmed state."""
        for scrap in self:
            if scrap.state != 'draft':
                raise UserError(_("Scrap order can only be confirmed from Draft state."))
            scrap.state = 'confirmed'
        return True

    def action_finance_approved(self):
        """Approve the scrap order, moving it from Confirmed to Approved state."""
        for scrap in self:
            if not self.env.user.has_group('custom_scrap_approval.group_scrap_finance_approver'):
                raise UserError(_("You do not have permission to approve scrap orders."))
            if scrap.state != 'confirmed':
                raise UserError(_("Scrap order can only be approved from Confirmed state."))
            scrap.state = 'finance_approved'
        return True
    def action_ceo_approved(self):
        """Approve the scrap order, moving it from Confirmed to Approved state."""
        for scrap in self:
            if not self.env.user.has_group('custom_scrap_approval.group_scrap_ceo_approver'):
                raise UserError(_("You do not have permission to approve scrap orders."))
            if scrap.state != 'finance_approved':
                raise UserError(_("Scrap order can only be approved from Confirmed state."))
            scrap.state = 'ceo_approved'
        return True

    def action_validate(self):
        """Validate the scrap order, moving it from Approved to Done state."""
        for scrap in self:
            if scrap.state != 'ceo_approved':
                raise UserError(_("Scrap order can only be validated from Approved state."))
            scrap.state = 'done'
            # Call the original validate method to process the stock move
            super(StockScrap, scrap).action_validate()
        return True

    def action_reject(self):
        """Open a wizard to input the rejection reason."""
        return {
            'name': _('Reject Scrap Order'),
            'type': 'ir.actions.act_window',
            'res_model': 'scrap.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_scrap_id': self.id},
        }

    def action_reset_draft(self):
        """Reset the scrap order to Draft state from Rejected."""
        for scrap in self:
            if scrap.state != 'rejected':
                raise UserError(_("Only rejected scrap orders can be reset to Draft."))
            scrap.state = 'draft'
            scrap.reject_reason = False
        return True
class ScrapRejectWizard(models.TransientModel):
    _name = 'scrap.reject.wizard'
    _description = 'Scrap Order Rejection Wizard'

    scrap_id = fields.Many2one('stock.scrap', string='Scrap Order', required=True)
    reject_reason = fields.Text(string='Reason for Rejection', required=True)

    def action_submit_reject(self):
        """Apply the rejection reason and set the scrap order to Rejected state."""
        self.ensure_one()
        self.scrap_id.write_reason = self.reject_reason
        self.scrap_id.state = 'rejected'
        return {'type': 'ir.actions.act_window_close'}