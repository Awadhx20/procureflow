from odoo import api, fields, models
from odoo.exceptions import UserError

class PurchaseRequest(models.Model):
    _name = 'procureflow.request'
    _description = 'Purchase Request'
    _rec_name = 'req_ref'

    name = fields.Char(
        string='Request Name',
        default='New',
        required=True,
        copy=False,
    )

    requester_id = fields.Many2one(
        'res.users',
        string='Requester',
        default=lambda self: self.env.user,
        required=True,
        readonly=True
    )

    department_id = fields.Many2one(
        'hr.department',
        string='Department',
    )

    request_date = fields.Date(
        default=fields.Date.today,
        required=True,
    )

    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        required=True,
    )

    currency_id = fields.Many2one(
        'res.currency',
        related='company_id.currency_id',
        store=True,
    )

    line_ids = fields.One2many(
        'procureflow.request.line',
        'request_id',
        string='Request Lines',
    )

    amount_total = fields.Monetary(
        string='Total',
        compute='_compute_amount_total',
        store=True,
        currency_field='currency_id',
    )

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('department_approved', 'Department Approved'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('ordered', 'Ordered'),
    ], default='draft', required=True)

    req_ref= fields.Char(
        string='Request Reference',
        copy=False,
        required=True,
        readonly=True,
        default="New"
    )

    @api.depends('line_ids.subtotal')
    def _compute_amount_total(self):
        for request in self:
            request.amount_total = sum(
                request.line_ids.mapped('subtotal')
            )


    @api.model_create_multi
    def create(self, vals_list):
        for record in vals_list:
            if record.get('req_ref', 'New') == 'New':
                sequence = self.env['ir.sequence'].next_by_code('Request.seq')
                if not sequence:
                    raise UserError("Sequence 'Request.seq' is not defined.")
                record['req_ref'] = sequence
        return super().create(vals_list)

    

            