from odoo import api, fields, models, _
from odoo.exceptions import UserError

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    approval_state = fields.Selection([
        ('waiting', 'Waiting'),
        ('to_approve', 'To Approve'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancel', 'Cancel')
    ], string='Approval State', default='waiting', readonly=True, copy=False)

    @api.model
    def create(self, vals):
        res = super().create(vals)
        if res.picking_type_id.warehouse_id.enable_manager_approval:
            res.approval_state = 'waiting'
        return res

    def action_submit_for_approval(self):
        self.ensure_one()
        if not self.picking_type_id.warehouse_id.responsible_manager_id:
            raise UserError(_('No responsible manager assigned to the warehouse.'))
        self.approval_state = 'to_approve'
        # Schedule activity for manager
        self.activity_schedule(
            'mail.mail_activity_data_todo',
            summary=_('Approve Warehouse Operation'),
            note=_('Please review and approve/reject this operation.'),
            user_id=self.picking_type_id.warehouse_id.responsible_manager_id.id
        )
        self.message_post(body=_('Submitted for approval.'))

    def action_approve(self):
        self.ensure_one()
        if self.approval_state != 'to_approve':
            raise UserError(_('Operation not in To Approve state.'))
        self.approval_state = 'approved'
        self.message_post(body=_('Approved by %s.') % self.env.user.name)
        self.activity_feedback(['mail.mail_activity_data_todo'])

    def action_reject(self):
        self.ensure_one()
        if self.approval_state != 'to_approve':
            raise UserError(_('Operation not in To Approve state.'))
        self.approval_state = 'rejected'
        self.message_post(body=_('Rejected by %s.') % self.env.user.name)
        self.activity_feedback(['mail.mail_activity_data_todo'])

    def action_resubmit(self):
        self.ensure_one()
        if self.approval_state != 'rejected':
            raise UserError(_('Operation not in Rejected state.'))
        self.action_submit_for_approval()
        self.message_post(body=_('Resubmitted for approval.'))

    def button_validate(self):
        self.ensure_one()
        if self.picking_type_id.warehouse_id.enable_manager_approval and self.approval_state != 'approved':
            raise UserError(_('Operation must be approved before validation.'))
        return super().button_validate()