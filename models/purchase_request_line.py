from odoo import api, fields, models
from odoo.exceptions import UserError, AccessError

class PurchaseRequestLine(models.Model):
    _name = 'procureflow.request.line'
    _description = 'Purchase Request Line'

    request_id = fields.Many2one(
        'procureflow.request',
         required=True,
        ondelete='cascade',
    )

    product_id = fields.Many2one(
        'product.product',
        required=True,
    )

    currency_id = fields.Many2one(
        'res.currency',
        related='request_id.currency_id',
        store=True,
    )

    quantity = fields.Float(
        default=1.0,
        required=True,
    )

    unit_price = fields.Monetary(
        string='Estimated Unit Price',
        currency_field='currency_id',
    )

    subtotal = fields.Monetary(
        compute='_compute_subtotal',
        store=True,
        currency_field='currency_id',
    )

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price


    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.unit_price = self.product_id.standard_price
        else:
            self.unit_price = 0.0


    def  _check_request_is_draft(self):
        for line in self:
            if line.request_id.state!='draft':
                raise UserError( 
                    "You can only change request lines while the request is in Draft."
                    )

    @api.model_create_multi
    def create(self ,vals):
        for line in vals:
            request_id=line.get('request_id') or self.env.context.get( 'default_request_id')

            if request_id:
                request = self.env['procureflow.request'].browse(request_id)

            if request.state != 'draft':
                raise UserError(
                    "You can only add lines to a draft request."
                )

        return super().create(vals)

    def write(self , vals):
        self._check_request_is_draft()
        if 'request_id' in vals:
            raise UserError('You cannot move a line to another request.')


        return super().write(vals)


    def unlink(self):
        self._check_request_is_draft()
        return super().unlink()

   
            