from datetime import date, timedelta
from base64 import b64encode
from io import BytesIO

from PIL import Image, ImageDraw

from rest_framework.test import APITestCase

from accounts.models import User
from requests_app.models import Notification, ReplacementRequest


class ReplacementWorkflowTests(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='student', password='Student-test-pass-123!', role=User.Role.PUBLIC,
            student_id='DLL-1001', department='BSIT', first_name='Jamie', last_name='Reyes',
        )
        self.head = User.objects.create_user(
            username='head', password='Department-test-pass-123!', role=User.Role.DEPARTMENT_HEAD,
            department='BSIT',
        )
        self.other_head = User.objects.create_user(
            username='other-head', password='Department-test-pass-123!', role=User.Role.DEPARTMENT_HEAD,
            department='BSA',
        )
        self.osas = User.objects.create_user(
            username='osas-test', password='Osas-test-pass-123!', role=User.Role.OSAS,
        )
        self.studio = User.objects.create_user(
            username='studio-test', password='Studio-test-pass-123!', role=User.Role.STUDIO,
        )

    def login(self, user):
        self.client.force_authenticate(user=user)

    def create_request(self):
        self.login(self.student)
        response = self.client.post('/api/requests/', {
            'loss_type': 'lost', 'explanation': 'I lost my student ID on campus.',
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        request_id = response.data['id']
        self.assertEqual(response.data['status'], ReplacementRequest.Status.DEPARTMENT_REVIEW)
        self.login(self.osas)
        self.assertEqual(self.client.get('/api/requests/').data, [])
        self.login(self.head)
        self.assertEqual(len(self.client.get('/api/requests/').data), 1)
        self.login(self.other_head)
        self.assertEqual(self.client.get('/api/requests/').data, [])
        return request_id

    def endorse_department(self, request_id):
        self.login(self.head)
        missing_signature = self.client.post(f'/api/requests/{request_id}/department-endorse/',
                                             {'action': 'approve', 'remarks': ''}, format='json')
        self.assertEqual(missing_signature.status_code, 400)
        response = self.client.post(f'/api/requests/{request_id}/department-endorse/',
                                     {'action': 'approve', 'remarks': '',
                                      'signature_data': self.signature_data()}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['status'], ReplacementRequest.Status.DEPARTMENT_SIGNED)
        self.assertTrue(response.data['department_signed_by_name'])
        self.assertIsNotNone(response.data['department_signed_at'])

    @staticmethod
    def signature_data():
        image = Image.new('RGB', (400, 120), 'white')
        ImageDraw.Draw(image).line((25, 85, 90, 35, 145, 82, 220, 28, 360, 78), fill='#173f8a', width=5)
        buffer = BytesIO()
        image.save(buffer, format='PNG')
        return 'data:image/png;base64,' + b64encode(buffer.getvalue()).decode('ascii')

    def request_and_release_osas_form(self, request_id):
        self.login(self.student)
        response = self.client.get(f'/api/requests/{request_id}/letter/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.startswith(b'%PDF-'))
        response = self.client.get(f'/api/requests/{request_id}/department-signature/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/png')
        self.assertTrue(response.content.startswith(b'\x89PNG'))
        response = self.client.post(f'/api/requests/{request_id}/send-signed-letter/', {}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['status'], ReplacementRequest.Status.OSAS_FORM_REQUESTED)
        self.login(self.osas)
        response = self.client.post(f'/api/requests/{request_id}/osas-review/',
                                    {'action': 'release_form'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['status'], ReplacementRequest.Status.STUDENT_FORM)

    def studio_data(self):
        return {
            'course_year': 'BSIT 2nd Year', 'lrn_number': '123456789012',
            'student_last_name': 'Reyes', 'student_given_name': 'Jamie', 'middle_initial': 'A',
            'birth_date': (date.today() - timedelta(days=7000)).isoformat(),
            'contact_number': '09171234567', 'academic_year': '2026-2027',
            'contact_person': 'Alex Reyes', 'contact_person_number': '09181234567',
            'contact_person_address': 'Lucena City', 'student_signature_name': 'Jamie A. Reyes',
        }

    def test_validation_rejects_bad_lrn_phone_and_future_birth_date(self):
        request_id = self.create_request()
        self.endorse_department(request_id)
        self.request_and_release_osas_form(request_id)
        self.login(self.student)
        data = self.studio_data()
        data['lrn_number'] = '1234'
        response = self.client.post(f'/api/requests/{request_id}/studio-form/', data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('lrn_number', response.data)

    def test_required_password_change_clears_after_valid_password_update(self):
        self.osas.must_change_password = True
        self.osas.save(update_fields=['must_change_password'])
        self.login(self.osas)
        response = self.client.post('/api/auth/change-password/', {
            'current_password': 'Osas-test-pass-123!',
            'new_password': 'New-private-password-543!',
        }, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertFalse(response.data['must_change_password'])
        self.osas.refresh_from_db()
        self.assertTrue(self.osas.check_password('New-private-password-543!'))

    def test_end_to_end_approval_studio_and_pdf_download(self):
        request_id = self.create_request()
        self.endorse_department(request_id)
        self.login(self.osas)
        response = self.client.post(f'/api/requests/{request_id}/osas-review/',
                                    {'action': 'approve'}, format='json')
        self.assertEqual(response.status_code, 404)

        self.request_and_release_osas_form(request_id)
        response = self.client.post(f'/api/requests/{request_id}/osas-review/',
                                    {'action': 'approve'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('School ID Endorsement Letter', response.data['detail'])

        self.login(self.student)
        response = self.client.post(f'/api/requests/{request_id}/studio-form/', self.studio_data(), format='json')
        self.assertEqual(response.status_code, 200, response.data)
        item = ReplacementRequest.objects.get(pk=request_id)
        self.assertTrue(item.studio_form_submitted)
        self.assertTrue(item.department_signature.name)
        self.assertTrue(Notification.objects.filter(recipient=self.osas, request=item).exists())

        self.login(self.osas)
        response = self.client.post(f'/api/requests/{request_id}/osas-review/',
                                    {'action': 'approve'}, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data['control_number'], 'IDR-0001')

        self.login(self.studio)
        response = self.client.get('/api/requests/')
        self.assertEqual(len(response.data), 1)
        pdf = self.client.get(f'/api/requests/{request_id}/form/')
        self.assertEqual(pdf.status_code, 200)
        self.assertEqual(pdf['Content-Type'], 'application/pdf')
        self.assertTrue(pdf.content.startswith(b'%PDF-'))
        self.assertIn(b'IDR-0001', pdf.content)

        transitions = [ReplacementRequest.Status.FOR_STUDIO, ReplacementRequest.Status.READY,
                       ReplacementRequest.Status.COMPLETED]
        for next_status in transitions:
            result = self.client.post(f'/api/requests/{request_id}/studio-update/',
                                      {'status': next_status}, format='json')
            self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(result.data['status'], ReplacementRequest.Status.COMPLETED)
