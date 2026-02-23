from odoo import fields, api, models
from odoo.exceptions import ValidationError


class ClinicBilling(models.Model):
    _name = 'clinic.billing'
    _description = 'Clinic Billing'
    _rec_name = 'appointment_id'
    _inherit = ['mail.thread']

    appointment_id = fields.Many2one(
        'clinic.appointments',
        string='Appointment',
        required=True,
        ondelete='cascade',
        tracking=True
    )

    patient_id = fields.Many2one(
        'clinic.patient',
        string='Patient',
        related='appointment_id.patient_id',
        store=True,
        readonly=True,
    )

    doctor_fee = fields.Float(
        string='Doctor Fee',
        related='appointment_id.doctor_id.consultation_fee',
        store=True,
        readonly=True,
        tracking=True
    )

    invoice_id = fields.Many2one(
        'account.move',
        string='Invoice',
        readonly=True,
        copy=False,
    )

    extra_services = fields.Float(string='Extra Services', default=0.0,tracking=True)
    total_amount = fields.Float(string='Total Amount', compute='_compute_total_amount', store=True)

    payment_status = fields.Selection(
        [('unpaid', 'Unpaid'), ('paid', 'Paid')],
        default='unpaid',
        string='Payment Status',
        readonly=True,
        store=True,
        tracking=True
    )

    @api.depends('doctor_fee', 'extra_services')
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = (rec.doctor_fee or 0) + (rec.extra_services or 0)

    @api.constrains('appointment_id')
    def _check_existing_bill(self):
        for rec in self:
            existing = self.search([('appointment_id', '=', rec.appointment_id.id), ('id', '!=', rec.id)])
            if existing:
                raise ValidationError('A bill for this appointment already exists.')

    def action_mark_paid(self):
        for rec in self:
            rec.payment_status = 'paid'

    def action_convert_to_invoice(self):
        self.ensure_one()

        if self.invoice_id:
            raise ValidationError('Invoice already created for this bill.')
        if not self.patient_id:
            raise ValidationError('No patient linked to this bill.')

        # ensure patient has partner
        self.patient_id._get_or_create_partner()
        partner = self.patient_id.partner_id

        # prepare invoice lines
        invoice_lines = []

        if self.doctor_fee:
            invoice_lines.append((0, 0, {
                'name': 'Doctor Consultation Fee',
                'quantity': 1,
                'price_unit': self.doctor_fee,
            }))

        if self.extra_services:
            invoice_lines.append((0, 0, {
                'name': 'Extra Services',
                'quantity': 1,
                'price_unit': self.extra_services,
            }))

        # create invoice
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': partner.id,
            'invoice_date': fields.Date.today(),
            'invoice_origin': f'Appointment #{self.appointment_id.id}',
            'invoice_line_ids': invoice_lines,
        })

        # link invoice
        self.invoice_id = invoice.id

        # open invoice form
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': invoice.id,
            'target': 'current',
        }
