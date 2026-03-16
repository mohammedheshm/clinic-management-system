from odoo import fields, models


class AccountPaymentInherit(models.Model):
    _inherit = "account.payment"

    payment_note = fields.Text(string="Payment Note")
    is_confirmed = fields.Boolean(string="Is Confirmed?", default=False)

    def action_confirm_payment(self):
        for payment in self:
            payment.is_confirmed = True
            if payment.move_id:
                invoices = payment.move_id.line_ids.mapped('move_id')
            else:
                invoices = self.env['account.move']
            for inv in invoices:
                if inv.state == 'draft':
                    inv.action_post()
