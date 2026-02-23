from odoo import models, api, fields, exceptions
from datetime import datetime, date
import re

from odoo.exceptions import ValidationError


class ClinicDoctor(models.Model):
    _name = 'clinic.doctor'
    _inherit = ['mail.thread']
    name = fields.Char(string='Name', required=True)
    specialty = fields.Char(string='Specialty')
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')
    working_hours = fields.Float(string='Working hours', help="Example: Sat–Thu 10:00 - 16:00")
    consultation_fee = fields.Float(string='Consultation Fee', tracking=True)
    active = fields.Boolean(default=True, tracking=True)

    # Link doctor to system user
    user_id = fields.Many2one('res.users', string='Related User', help='Link doctor to a user account')

    @api.constrains('phone')
    def _check_phone(self):
        for rec in self:
            if rec.phone and not rec.phone.isdigit():
                raise ValidationError("Phone must contain only digits")

    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            if rec.email:
                regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
                if not re.match(regex, rec.email):
                    raise ValidationError("Invalid email format")

    @api.model
    def create(self, vals):
        doctor = super().create(vals)
        if doctor.user_id:
            for appt in self.env['clinic.appointments'].search([('doctor_id', '=', doctor.id)]):
                appt.doctor_id.user_id = doctor.user_id.id
        return doctor
