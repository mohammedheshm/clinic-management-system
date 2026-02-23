from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError
from datetime import timedelta, datetime


class TestClinicManagementSystem(TransactionCase):
    def setUp(self):
        super().setUp()

        self.patient = self.env['clinic.patient'].create({
            'full_name': 'Mohammed Hesham',
            'phone': '01255',
            'email': 'm@gmail.com',
        })

        self.doctor = self.env['clinic.doctor'].create({
            'name': 'Dr Hassan',
            'phone': '01111111',
            'consultation_fee': 200,
        })

    def test_patient_invalid_phone(self):
        with self.assertRaises(ValidationError):
            self.env['clinic.patient'].create({
                'full_name': 'Mohammed Hesham',
                'phone': '010ABC',
                'email': 'm@gmail.com',
            })

    def test_doctor_invalid_phone(self):
        with self.assertRaises(ValidationError):
            self.env['clinic.doctor'].create({
                'name': 'Dr Wrong',
                'phone': 'ABC123',
            })

    def test_future_appointment_required(self):
        past_time = datetime.now() - timedelta(days=1)
        with self.assertRaises(ValidationError):
            self.env['clinic.appointments'].create({
                'patient_id': self.patient.id,
                'doctor_id': self.doctor.id,
                'appointment_datetime': past_time,
            })

    def test_double_booking(self):
        future_time = datetime.now() + timedelta(days=1)
        self.env['clinic.appointments'].create({
            'patient_id': self.patient.id,
            'doctor_id': self.doctor.id,
            'appointment_datetime': future_time,
        })
        with self.assertRaises(ValidationError):
            self.env['clinic.appointments'].create({
                'patient_id': self.patient.id,
                'doctor_id': self.doctor.id,
                'appointment_datetime': future_time,
            })

    def test_medical_record_duplicate_raises(self):
        future_time = datetime.now() + timedelta(days=2)
        appointment = self.env['clinic.appointments'].create({
            'patient_id': self.patient.id,
            'doctor_id': self.doctor.id,
            'appointment_datetime': future_time,
        })
        self.env['clinic.medical.record'].create({
            'appointment_id': appointment.id,
        })

        with self.assertRaises(ValidationError):
            self.env['clinic.medical.record'].create({
                'appointment_id': appointment.id,
            })

    def test_medical_record_create_success(self):
        future_time = datetime.now() + timedelta(days=2)
        appointment = self.env['clinic.appointments'].create({
            'patient_id': self.patient.id,
            'doctor_id': self.doctor.id,
            'appointment_datetime': future_time,
        })
        medical_record = self.env['clinic.medical.record'].create({
            'appointment_id': appointment.id,
        })
        self.assertEqual(medical_record.appointment_id.id, appointment.id)
