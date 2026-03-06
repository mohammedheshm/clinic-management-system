from datetime import date

from odoo import fields, models, api
from odoo.exceptions import UserError


class AccountMoveInherit(models.Model):
    _inherit = "account.move"

    internal_note = fields.Text(string="Internal Note")
    due_days = fields.Integer(string="Days Until Due", compute="_compute_due_days", tracking=True, store=True)
    high_risk = fields.Boolean(string="High Risk", compute="_compute_due_days", store=True)

    @api.depends('invoice_date_due')
    def _compute_due_days(self):
        for rec in self:
            if rec.invoice_date_due:
                rec.due_days = (rec.invoice_date_due - date.today()).days
                rec.high_risk = rec.due_days < 0
            else:
                rec.due_days = 0
                rec.high_risk = False

    def action_mark_as_paid(self):
        for rec in self:
            if rec.high_risk:
                raise UserError("Invoice is High Risk!")
            rec.action_post()
