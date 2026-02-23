import math

from odoo import http
from odoo.http import request
import json
from urllib.parse import parse_qs


class ClinicApi(http.Controller):

    @http.route('/api/test1', type='http', auth='none', methods=['GET'], csrf=False)
    def test_endpoint(self):
        print("inside test_endpoint")
        return "Hello from clinic_test_endpoint"

    @http.route('/api/patient', type='http', auth='none', methods=['POST'], csrf=False)
    def create_patient(self):
        try:
            args = request.httprequest.data.decode()
            vals = json.loads(args)
            if not vals.get('full_name'):
                return request.make_json_response({
                    'error': 'Patient name required',
                }, status=400)

            patient = request.env['clinic.patient'].sudo().create(vals)
            if patient:
                return request.make_json_response({
                    'message': 'Patient created successfully',
                    'id': patient.id,
                    'full_name': patient.full_name,
                    'phone': patient.phone,

                }, status=201)
        except Exception as error:
            return request.make_json_response({
                'error': str(error),
            }, status=400)

    @http.route('/api/patient/<int:patient_id>', type='http', auth='none', methods=['GET'], csrf=False)
    def get_one_patient(self, patient_id):
        try:
            patient = request.env['clinic.patient'].sudo().search([('id', '=', patient_id)])
            if not patient:
                return request.make_json_response({
                    'error': 'Patient not found',
                }, status=400)
            return request.make_json_response({
                'id': patient.id,
                'full_name': patient.full_name,
                'phone': patient.phone,

            }, status=200)
        except Exception as error:
            return request.make_json_response({
                'error': str(error),
            }, status=400)

    @http.route('/api/patient/<int:patient_id>', type='http', auth='none', methods=['PUT'], csrf=False)
    def update_patient(self, patient_id):
        try:
            patient = request.env['clinic.patient'].sudo().search([('id', '=', patient_id)])
            if not patient:
                return request.make_json_response({
                    'error': 'Patient not found',
                }, status=400)
            args = request.httprequest.data.decode()
            vals = json.loads(args)
            patient.write(vals)
            return request.make_json_response({
                'message': 'Patient updated successfully',
                'id': patient.id,
                'full_name': patient.full_name,
                'phone': patient.phone,
            }, status=200)
        except Exception as error:
            return request.make_json_response({
                'message': str(error)
            }, status=400)

    @http.route('/api/patient/<int:patient_id>', type='http', auth='none', methods=['DELETE'], csrf=False)
    def delete_patient(self, patient_id):
        try:
            patient = request.env['clinic.patient'].sudo().search([('id', '=', patient_id)], limit=1)
            if not patient:
                return request.make_json_response({
                    "error": "Patient ID doesn't exist!",
                }, status=400)
            patient.unlink()
            return request.make_json_response({
                "message": "Patient has been deleted successfully"
            }, status=200)
        except Exception as error:
            return request.make_json_response({
                'error': str(error)
            }, status=400)

    @http.route('/api/patients', type='http', auth='none', methods=['GET'], csrf=False)
    def get_all_patients(self):
        try:
            patient = request.env['clinic.patient'].sudo().search([])
            if not patient:
                return request.make_json_response({
                    'error': 'Patient not found',
                }, status=400)

            result = []
            for p in patient:
                result.append({
                    'id': p.id,
                    'full_name': p.full_name,
                    'phone': p.phone,
                    'email': p.email,
                    'address': p.address,
                })
            return request.make_json_response({
                'patients': result,
            }, status=200)
        except Exception as error:
            return request.make_json_response({
                'error': str(error),
            }, status=400)

    @http.route('/api/appointment/<int:appointment_id>', type='http', auth='none', methods=['GET'], csrf=False)
    def get_one_appointment(self, appointment_id):

        try:
            appointment = request.env['clinic.appointments'].sudo().search([('id', '=', appointment_id)])
            if not appointment:
                return request.make_json_response({
                    'error': 'Appointment not found',
                }, status=400)

            patient_info = []
            if appointment.patient_id:
                patient_info.append({
                    'id': appointment.patient_id,
                    'full_name': appointment.patient_id.full_name,
                    'phone': appointment.patient_id.phone,
                    'email': appointment.patient_id.email,
                })

            doctor_info = []
            if appointment.doctor_id:
                doctor_info.append({
                    'id': appointment.doctor_id.id,
                    'name': appointment.doctor_id.name,
                    'specialty': appointment.doctor_id.specialty if hasattr(appointment.doctor_id, 'specialty') else '',
                    'consultation_fee': appointment.doctor_id.consultation_fee,
                    'phone': appointment.doctor_id.phone if hasattr(appointment.doctor_id, 'phone') else '',
                })

            billings_info = []
            for p in appointment.billing_ids:
                billings_info.append({
                    'id': p.id,
                    'doctor_fee': p.doctor_fee,
                    'extra_services': p.extra_services,
                    'total_amount': p.total_amount,
                    'payment_status': p.payment_status,
                    'invoice_id': p.invoice_id.id if p.invoice_id else None,
                })
            return request.make_json_response({
                'appointment_info': {
                    'id': appointment.id,
                    'state': appointment.state,
                    'duration': appointment.duration,
                    'appointment_datetime': appointment.appointment_datetime,

                },
                'patient_info': patient_info,
                'doctor_info': doctor_info,
                'billings_info': billings_info,

            }, status=200)
        except Exception as error:
            return request.make_json_response({
                'error': str(error),
            }, status=400)

    @http.route('/api/appointments', type='http', auth='none', methods=['GET'], csrf=False)
    def get_all_appointments(self):

        try:
            params = parse_qs(request.httprequest.query_string.decode('utf-8'))
            page = int(params.get('page', [1])[0])
            limit = int(params.get('limit', [5])[0])
            offset = (page - 1) * limit
            total_appointment = request.env['clinic.appointments'].sudo().search_count([])

            appointments = request.env['clinic.appointments'].sudo().search([], order='id desc', limit=limit,
                                                                            offset=offset)
            if not appointments:
                return request.make_json_response({
                    'error': 'Appointment not found',
                }, status=400)

            result = []
            for appointment in appointments:
                patient_info = []
                if appointment.patient_id:
                    patient_info.append({
                        'id': appointment.patient_id,
                        'full_name': appointment.patient_id.full_name,
                        'phone': appointment.patient_id.phone,
                        'email': appointment.patient_id.email,
                    })

                doctor_info = []
                if appointment.doctor_id:
                    doctor_info.append({
                        'id': appointment.doctor_id.id,
                        'name': appointment.doctor_id.name,
                        'specialty': appointment.doctor_id.specialty if hasattr(appointment.doctor_id,
                                                                                'specialty') else '',
                        'consultation_fee': appointment.doctor_id.consultation_fee,
                        'phone': appointment.doctor_id.phone if hasattr(appointment.doctor_id, 'phone') else '',
                    })

                billings_info = []
                for p in appointment.billing_ids:
                    billings_info.append({
                        'id': p.id,
                        'doctor_fee': p.doctor_fee,
                        'extra_services': p.extra_services,
                        'total_amount': p.total_amount,
                        'payment_status': p.payment_status,
                        'invoice_id': p.invoice_id.id if p.invoice_id else None,
                    })

                result.append({
                    'appointment_info': {
                        'id': appointment.id,
                        'state': appointment.state,
                        'duration': appointment.duration,
                        'appointment_datetime': appointment.appointment_datetime,

                    },
                    'patient_info': patient_info,
                    'doctor_info': doctor_info,
                    'billings_info': billings_info,

                })
            total_pages = math.ceil(total_appointment / limit) if limit else 1

            return request.make_json_response({
                "pagination": {
                    "current_page": page,
                    "per_page": limit,
                    "total_records": total_appointment,
                    "total_pages": total_pages,
                },
                'appointments': result
            }, status=200)


        except Exception as error:
            return request.make_json_response({
                'error': str(error),
            }, status=400)

    @http.route('/api/appointment', type='http', auth='none', methods=['POST'], csrf=False)
    def create_appointments(self):

        try:
            vals = json.loads(request.httprequest.data.decode() or "{}")

            if not vals.get('patient_id'):
                return request.make_json_response({'error': 'Patient is required'}, status=400)

            if not vals.get('doctor_id'):
                return request.make_json_response({'error': 'Doctor is required'}, status=400)

            patient = request.env['clinic.patient'].sudo().browse(vals.get('patient_id'))
            if not patient.exists():
                return request.make_json_response({'error': 'Patient not found'}, status=404)

            doctor = request.env['clinic.doctor'].sudo().browse(vals.get('doctor_id'))
            if not doctor.exists():
                return request.make_json_response({'error': 'Doctor not found'}, status=404)

            existing = request.env['clinic.appointments'].sudo().search([
                ('doctor_id', '=', vals.get('doctor_id')),
                ('appointment_datetime', '=', vals.get('appointment_datetime'))
            ])
            if existing:
                return request.make_json_response({
                    'error': 'Doctor already has appointment at this time'
                }, status=400)

            billing_data = vals.pop('billing', None)

            appointment = request.env['clinic.appointments'].sudo().create(vals)

            created_bill = None

            if billing_data:
                billing_data.update({
                    'appointment_id': appointment.id,
                    'extra_services': billing_data.get('extra_services', 0),
                    'total_amount': appointment.doctor_id.consultation_fee + billing_data.get('extra_services', 0)
                })
                created_bill = request.env['clinic.billing'].sudo().create(billing_data)

            response = {
                'message': 'Appointment created successfully',
                'appointment': {
                    'id': appointment.id,
                    'state': appointment.state,
                    'appointment_datetime': appointment.appointment_datetime,
                }
            }

            if created_bill:
                response['billing'] = {
                    'id': created_bill.id,
                    'total_amount': created_bill.total_amount,
                    'payment_status': created_bill.payment_status,
                }

            return request.make_json_response(response, status=201)

        except Exception as error:
            return request.make_json_response({'error': str(error)}, status=400)

    @http.route('/api/appointment/<int:appointment_id>', type='http', auth='none', methods=['PUT'], csrf=False)
    def update_appointment(self, appointment_id):
        try:
            appointment = request.env['clinic.appointments'].sudo().search([('id', '=', appointment_id)], limit=1)
            if not appointment:
                return request.make_json_response({
                    'error': 'Appointment not found'
                }, status=400)
            args = request.httprequest.data.decode()
            vals = json.loads(args)

            if 'patient_id' in vals and not vals['patient_id']:
                return request.make_json_response({'error': 'Patient is required'}, status=400)
            if 'doctor_id' in vals and not vals['doctor_id']:
                return request.make_json_response({'error': 'Doctor is required'}, status=400)

            billing_data = vals.pop('billing', None)

            appointment.write(vals)

            created_bill = None
            if billing_data:
                billing = appointment.billing_ids[:1]
                if billing:
                    billing.write({
                        'extra_services': billing_data.get('extra_services', 0),
                        'total_amount': appointment.doctor_id.consultation_fee + billing_data.get('extra_services', 0)
                    })
                    created_bill = billing
                else:
                    created_bill = request.env['clinic.billing'].sudo().create({
                        'appointment_id': appointment.id,
                        'extra_services': billing_data.get('extra_services', 0),
                        'total_amount': appointment.doctor_id.consultation_fee + billing_data.get('extra_services', 0)
                    })

            response = {
                'message': 'Appointment updated successfully',
                'appointment': {
                    'id': appointment.id,
                    'state': appointment.state,
                    'appointment_datetime': appointment.appointment_datetime,
                    'duration': appointment.duration,
                }
            }
            if created_bill:
                response['billing'] = {
                    'id': created_bill.id,
                    'total_amount': created_bill.total_amount,
                    'payment_status': created_bill.payment_status,
                }
            return request.make_json_response(response, status=200)
        except Exception as error:
            return request.make_json_response({
                'error': str(error)
            }, status=400)

    @http.route('/api/appointment/<int:appointment_id>', type='http', auth='none', methods=['DELETE'], csrf=False)
    def delete_appointment(self, appointment_id):

        appointment = request.env['clinic.appointments'].sudo().search([('id', '=', appointment_id)], limit=1)
        if not appointment:
            return request.make_json_response({
                'error': 'Appointment not found'
            }, status=400)
        appointment.unlink()
        return request.make_json_response({
            'message': f'Appointment {appointment_id} deleted successfully'
        }, status=200)
