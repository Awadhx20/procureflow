from odoo import api, fields, models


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