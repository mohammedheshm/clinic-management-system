from odoo import fields, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    approval_note = fields.Text(string="Approval Note", tracking=True)
    sales_region = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
    ], string="Sales Region", tracking=True)

    approval_state = fields.Selection([
        ('draft', 'Draft'),
        ('under_approval', 'Under Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),

    ], default='draft', string="Approval Status", tracking=True)

    is_approved = fields.Boolean(string="Is Approved", default=False, tracking=True)

    def action_submit_approval(self):
        for order in self:
            if order.amount_total < 1000:
                raise UserError("Amount must be greater than 1000 to submit for approval.")
            order.approval_state = 'under_approval'

    def action_approve(self):
        for order in self:
            if not order.approval_note:
                raise UserError("Cannot approve without approval note.")
            order.approval_state = 'approved'
            order.is_approved = True

    def action_reject(self):
        for order in self:
            order.approval_state = 'rejected'
            order.is_approved = False
