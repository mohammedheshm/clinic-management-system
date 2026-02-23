from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ClinicAppointments(models.Model):
    _name = 'clinic.appointments'
    _inherit = ['mail.thread']
    patient_id = fields.Many2one('clinic.patient', string='Patient', required=True,tracking=True)
    doctor_id = fields.Many2one('clinic.doctor', string='Doctor', required=True,tracking=True)
    billing_ids = fields.One2many('clinic.billing', 'appointment_id', string='Bills', readonly=True)
    appointment_datetime = fields.Datetime(string='Appointment Date & time', required=True,tracking=True)
    duration = fields.Float(string='Duration (Hours)', default=0.5,tracking=True)
    end_datetime = fields.Datetime(string='End Time', compute='_compute_end_datetime', store=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], default='draft', tracking=True)

    @api.depends('appointment_datetime', 'duration')
    def _compute_end_datetime(self):
        for rec in self:
            if rec.appointment_datetime:
                rec.end_datetime = rec.appointment_datetime + timedelta(hours=rec.duration or 0)
            else:
                rec.end_datetime = False

    @api.constrains('appointment_datetime')
    def _check_future_date(self):
        for rec in self:
            if rec.appointment_datetime and rec.appointment_datetime < fields.Datetime.now():
                raise ValidationError('Appointment must be in the future')

    @api.constrains('doctor_id', 'appointment_datetime', 'end_datetime')
    def _check_double_booking(self):
        for rec in self:
            if not rec.doctor_id or not rec.appointment_datetime or not rec.end_datetime:
                continue

            domain = [
                ('id', '!=', rec.id),
                ('doctor_id', '=', rec.doctor_id.id),
                ('state', '!=', 'cancelled'),
                ('appointment_datetime', '<', rec.end_datetime),
                ('end_datetime', '>', rec.appointment_datetime),
            ]

            if self.search_count(domain):
                raise ValidationError('This doctor already has an appointment during this time.')

    def action_confirm(self):
        self.state = 'confirmed'

    def action_start(self):
        self.state = 'in_progress'

    def action_done(self):
        self.state = 'done'

    def action_cancel(self):
        self.state = 'cancelled'

    @api.model
    def create(self, vals):
        if self.env.user.has_group('clinic_management_system.doctor_group') and not self.env.user.has_group(
                'clinic_management_system.doctor_admin_group'):
            doctor = self.env['clinic.doctor'].search([('user_id', '=', self.env.user.id)], limit=1)
            if doctor:
                vals['doctor_id'] = doctor.id
        return super().create(vals)

    @api.constrains('state')
    def _check_billing_before_done(self):
        for rec in self:
            if rec.state == 'done':
                billing = self.env['clinic.billing'].search([('appointment_id', '=', rec.id)], limit=1)
                if not billing:
                    raise ValidationError('You cannot mark this appointment as done without generating a bill.')

    def action_generate_bill(self):
        self.ensure_one()
        billing_model = self.env['clinic.billing']
        existing_bill = billing_model.search([('appointment_id', '=', self.id)], limit=1)

        if existing_bill:
            bill = existing_bill
        else:
            bill = billing_model.create({'appointment_id': self.id})
        return {
            'type': 'ir.actions.act_window',
            'name': 'Clinic Billing',
            'res_model': 'clinic.billing',
            'view_mode': 'form',
            'res_id': bill.id,
            'target': 'current',
        }
