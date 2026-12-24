from odoo import api, fields, models
from odoo.exceptions import UserError, AccessError


class PurchaseRequest(models.Model):
    _name = "procureflow.request"
    _description = "Purchase Request"
    _rec_name = "req_ref"

    name = fields.Char(
        string="Request Name",
        default="New",
        required=True,
        copy=False,
    )

    requester_id = fields.Many2one(
        "res.users",
        string="Requester",
        default=lambda self: self.env.user,
        required=True,
        readonly=True,
    )

    department_id = fields.Many2one(
        "hr.department",
        string="Department",
    )

    request_date = fields.Date(
        default=fields.Date.today,
        required=True,
    )

    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        required=True,
    )

    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        store=True,
    )

    line_ids = fields.One2many(
        "procureflow.request.line",
        "request_id",
        string="Request Lines",
    )

    amount_total = fields.Monetary(
        string="Total",
        compute="_compute_amount_total",
        store=True,
        currency_field="currency_id",
    )

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("department_approved", "Department Approved"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
            ("ordered", "Ordered"),
        ],
        default="draft",
        required=True,
    )
    rejection_reason = fields.Text(
        string='Rejection Reason',
        readonly=True,
        copy=False,
    )
    req_ref = fields.Char(
        string="Request Reference",
        copy=False,
        required=True,
        readonly=True,
        default="New",
    )

    @api.depends("line_ids.subtotal")
    def _compute_amount_total(self):
        for request in self:
            request.amount_total = sum(request.line_ids.mapped("subtotal"))

    @api.model_create_multi
    def create(self, vals_list):
        for record in vals_list:
            record["state"] = "draft"
            if record.get("req_ref", "New") == "New":
                sequence = self.env["ir.sequence"].next_by_code("Request.seq")
                if not sequence:
                    raise UserError("Sequence 'Request.seq' is not defined.")
                record["req_ref"] = sequence
        return super().create(vals_list)

    def write(self, vals):
        if "state" in vals:
            raise UserError("Use the workflow buttons to change the state.")
        if any(request.state != "draft" for request in self):
            raise UserError("You can only edit draft requests.")
        return super().write(vals)

    def action_submit(self):
        self.ensure_one()
        self.check_access("write")

        if self.requester_id != self.env.user:
            raise AccessError("You can only submit your own requests.")
        if self.state != "draft":
            raise UserError("Only draft requests can be submitted.")
        if not self.department_id:
            raise UserError("Please select a department before submitting the request.")
        if not self.line_ids:
            raise UserError("Please add at least one product.")
        for line in self.line_ids:
            if line.quantity <= 0 or line.unit_price < 0:
                raise UserError("Invalid quantity or unit price.")

        return super().write({"state": "submitted"})

    def action_department_approve(self):
        self.ensure_one()
        self.check_access("write")
        if not self.env.user.has_group("procureflow.group_procureflow_manager"):
            raise AccessError("You do not have permission to approve this request.")
        if self.state != "submitted":
            raise UserError("Only submitted requests can be approved.")

        if self.department_id.manager_id.user_id != self.env.user:
            raise AccessError("You are not the manager of this department.")

        if self.requester_id == self.env.user:
            raise AccessError("You cannot approve your own request.")

        if self.amount_total < 10000:
            return super().write({"state": "approved"})

        return super().write({"state": "department_approved"})

    def action_final_approve(self):
        self.ensure_one()
        self.check_access("write")
        if not self.env.user.has_group("procureflow.Procurement_Approver_group"):
            raise AccessError("You do not have permission to approve this request.")

        if self.state != "department_approved":
            raise UserError("Department approval is required")

        if self.requester_id == self.env.user:
            raise AccessError("You cannot approve your own request.")

        return super().write({"state": "approved"})


    def _check_rejection_authority(self):
        self.ensure_one()

        if self.state not in ('submitted', 'department_approved'):
            raise UserError(
                "Only submitted or department-approved requests can be rejected."
            )

        if self.requester_id == self.env.user:
            raise AccessError("You cannot reject your own request.")

        if self.state == 'submitted':
            if not self.env.user.has_group(
                'procureflow.group_procureflow_manager'
            ):
                raise AccessError(
                    "Only a department manager can reject this request."
                )

            department_manager = self.department_id.sudo().manager_id.user_id
            if department_manager != self.env.user:
                raise AccessError(
                    "You are not the manager of this department."
                )

        if self.state == 'department_approved':
            if not self.env.user.has_group(
                'procureflow.Procurement_Approver_group'
            ):
                raise AccessError(
                    "Only a procurement approver can reject this request."
                )


    def action_reject_request(self):
        self.ensure_one()
        self.check_access('write')
        self._check_rejection_authority()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Reject Purchase Request',
            'res_model': 'procureflow.rejection.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_request_id': self.id,
            },
        }


    def action_reject_with_reason(self, reason):
        self.ensure_one()
        self.check_access('write')
        self._check_rejection_authority()

        reason = (reason or '').strip()
        if not reason:
            raise UserError("Please enter a rejection reason.")

        return super().write({
            'state': 'rejected',
            'rejection_reason': reason,
        })