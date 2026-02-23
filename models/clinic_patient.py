import re
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import datetime, date


class ClinicPatient(models.Model):
    _name = 'clinic.patient'
    _rec_name = 'full_name'
    code = fields.Char(string='Patient Code', readonly=True, default='New')
    full_name = fields.Char(string='Full Name', required=True, )
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
    ], string='Gender')
    date_of_birth = fields.Date(string='Date of Birth')
    age = fields.Integer(string='Age', compute='_compute_age')

    phone = fields.Char(string='Phone Number', required=True)
    email = fields.Char(string='Email Address', required=True)
    address = fields.Text(string='Address')
    emergency_contact = fields.Char(string='Emergency Contact')

    blood_type = fields.Selection([
        ('a+', 'A+'), ('a-', 'A-'),
        ('b+', 'B+'), ('b-', 'B-'),
        ('ab+', 'AB+'), ('ab-', 'AB-'),
        ('o+', 'O+'), ('o-', 'O-'),
    ], string="Blood Type")

    active = fields.Boolean(default=True)

    partner_id = fields.Many2one('res.partner', string='Related Partner', readonly=True, copy=False)

    @api.depends('date_of_birth')
    def _compute_age(self):
        for rec in self:
            if rec.date_of_birth:
                today = date.today()
                rec.age = today.year - rec.date_of_birth.year - (
                        (today.month, today.day) < (rec.date_of_birth.month, rec.date_of_birth.day)
                )
            else:
                rec.age = 0

    @api.model
    def create(self, vals):
        if vals.get('code', 'New') == 'New':
            vals['code'] = self.env['ir.sequence'].next_by_code('clinic_seq')
        return super().create(vals)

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

    def _get_or_create_partner(self):
        for rec in self:
            if not rec.partner_id:
                partner = self.env['res.partner'].create({
                    'name': rec.full_name,
                    'is_company': False,
                })
                rec.partner_id = partner.id
