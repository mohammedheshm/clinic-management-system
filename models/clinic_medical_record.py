from odoo import fields, api, models


class ClinicMedicalRecord(models.Model):
    _name = 'clinic.medical.record'
    _description = 'Medical Record'
    _rec_name = 'appointment_id'
    _order = 'create_date desc'

    appointment_id = fields.Many2one(
        'clinic.appointments',
        string='Appointment',
        required=True,
        ondelete='cascade',
    )

    patient_id = fields.Many2one(
        'clinic.patient',
        string='Patient',
        related='appointment_id.patient_id',
        store=True,
        readonly=True,
    )

    doctor_id = fields.Many2one(
        'clinic.doctor',
        string='Doctor',
        related='appointment_id.doctor_id',
        store=True,
        readonly=True,
    )

    diagnosis = fields.Text(string='Diagnosis')
    symptoms = fields.Text(string='Symptoms')
    prescription = fields.Text(string='Prescription')
    notes = fields.Text(string='Notes')

    _sql_constraints = [
        (
            'unique_appointment_medical_record',
            'unique(appointment_id)',
            'This appointment already has a medical record!'
        )
    ]

    @api.model
    def create(self, vals):
        if self.env.user.has_group('clinic_management_system.doctor_group'):
            appointment_id = vals.get('appointment_id')
            if appointment_id:
                appointment = self.env['clinic.appointments'].browse(appointment_id)
                vals['doctor_id'] = appointment.doctor_id.id
        return super().create(vals)
