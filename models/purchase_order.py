
from odoo import models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def button_approve(self, force=False):
        result = super().button_approve(force=force)

        confirmed_orders = self.filtered(
            lambda order: order.state == "purchase"
        )

        requests = self.env["procureflow.request"].search([
            ("purchase_order_id", "in", confirmed_orders.ids),
            ("state", "=", "approved"),
        ])

        requests._mark_ordered()

        return result
    



    def button_cancel(self):
        result = super().button_cancel()

        cancelled_orders = self.filtered(
            lambda order: order.state == "cancel"
        )

        requests = self.env["procureflow.request"].search([
            ("purchase_order_id", "in", cancelled_orders.ids),
        ])

        requests._mark_cancelled()

        return result