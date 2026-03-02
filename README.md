# 🏥 Clinic Management System (CMS)

A full-featured Clinic Management System built using Odoo Backend (Python + ORM + XML) without
using OWL. The system is designed to manage clinic operations including patients, doctors, appointments,
medical records, billing, and reports

---

##  Key Features

- Patient Management (CRUD, validations, auto-generated code)
- Doctor Management (specialties, fees, user linkage)
- Appointment Workflow (Draft → Confirmed → In Progress → Done → Cancelled)
- Medical Records (one record per appointment)
- Billing System (computed totals, payment tracking)
- Reports (Pivot & Graph views)
- Role-Based Security (Admin, Doctor, Receptionist, Accountant)
- REST APIs (Patients, Appointments, Billing)

---
##  Tools

- Odoo Framework
- Python (Odoo ORM)
- XML (Views & Security)
- PostgreSQL
- Git & GitHub
- Postman (API Testing)

---

##  Business Logic & Validations

- Prevent double booking
- Future appointment validation
- Prevent deleting linked records
- Computed fields & constraints
- Workflow state management

---
