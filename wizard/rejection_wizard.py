from odoo import fields, models
from odoo.exceptions import UserError


class ProcureFlowRejectionWizard(models.TransientModel):
    _name = 'procureflow.rejection.wizard'
    _description = 'Reject Purchase Request'

    
    request_id = fields.Many2one(
        'procureflow.request',
        string='Purchase Request',
        required=True,
        readonly=True,
    )
    reason = fields.Text(
        string='Rejection Reason',
        required=True,
    )




    def action_confirm_rejection(self):
        self.ensure_one()

        reason = (self.reason or '').strip()
        if not reason:
            raise UserError("Please enter a rejection reason.")

        self.request_id.action_reject_with_reason(reason)

        return {'type': 'ir.actions.act_window_close'}

    


    