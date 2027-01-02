import io
import json
import re
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import (
    TeamMember, PopUpLead, Director, ManagingDirector, OfferLetterAchievement,
    Registration, PendingRegistration, TempUploadedPhoto, PasswordResetOTP,
    StoredMediaFile, Certificate,
    TestCategory, TestSubject, Test, Question, AnswerOption, StudentProfile, TestAttempt, StudentAnswer, TestResult, SkillTestCertificate
)


class TeamMemberBackendTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='admin_test',
            email='admin@mauryatechnical.in',
            password='StrongPassword123!'
        )
        self.regular_user = User.objects.create_user(
            username='regular_test',
            email='user@mauryatechnical.in',
            password='UserPassword123!'
        )
        self.ayushi = TeamMember.objects.create(
            name='Miss. Ayushi Singh',
            role='Assistant Director',
            qualification='Diploma, B.Tech (CSE)',
            organization='Maurya Technical Private Limited',
            image_url='/static/images/team_ayushi_singh.webp',
            display_order=1,
            show_on_home=True,
            is_active=True,
        )
        self.sanyogita = TeamMember.objects.create(
            name='Miss. Sanyogita Rauniyar',
            role='Center Incharge',
            qualification='Diploma, B.Tech (CSE)',
            organization='Maurya Technical Private Limited',
            image_url='/static/images/team_sangeeta_rautiya.webp',
            display_order=2,
            show_on_home=True,
            is_active=True,
        )
        self.kajal = TeamMember.objects.create(
            name='Miss. Kajal Chauhan',
            role='Center Manager',
            qualification='Diploma, B.Tech (CSE)',
            organization='Maurya Technical Private Limited',
            image_url='/static/images/team_kapil_chauhan.webp',
            display_order=3,
            show_on_home=True,
            is_active=True,
        )
        self.hidden_member = TeamMember.objects.create(
            name='Vivek Kushawaha',
            role='Founder & Director',
            qualification='M.Tech',
            image_url='/static/images/director_vivek_kushawaha.webp',
            display_order=0,
            show_on_home=False,
            is_active=True,
        )
        self.inactive_member = TeamMember.objects.create(
            name='Inactive Staff',
            role='Former Trainer',
            show_on_home=True,
            is_active=False,
        )

    def test_home_view_renders_active_home_team_members_dynamically(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('Miss. Ayushi Singh', html)
        self.assertIn('Miss. Sanyogita Rauniyar', html)
        self.assertIn('Miss. Kajal Chauhan', html)
        self.assertNotIn('Inactive Staff', html)
        # Marquee pads to at least 6 items per half so Set 1 + Set 2 >= 12 cards
        self.assertGreaterEqual(len(response.context['team_marquee_items']), 6)
        self.assertEqual(
            [m.name for m in response.context['team_members']],
            ['Miss. Ayushi Singh', 'Miss. Sanyogita Rauniyar', 'Miss. Kajal Chauhan']
        )

    def test_photo_src_prefers_uploaded_file_over_image_url(self):
        self.assertEqual(self.ayushi.photo_src, '/static/images/team_ayushi_singh.webp')
        uploaded = SimpleUploadedFile('avatar.png', b'fake-png-bytes', content_type='image/png')
        member = TeamMember.objects.create(
            name='Uploaded Photo Member',
            role='Trainer',
            image_url='/static/images/fallback.png',
            photo=uploaded,
        )
        self.assertIn('/media/team_photos/avatar', member.photo_src)
        member.photo.delete(save=False)

    def test_team_members_api_list_and_filters(self):
        url = reverse('team_members_api')
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(data['count'], 4)

        home_res = self.client.get(f'{url}?home_only=1')
        self.assertEqual(home_res.status_code, 200)
        self.assertEqual(home_res.json()['count'], 3)

        role_res = self.client.get(f'{url}?role=Manager')
        self.assertEqual(role_res.status_code, 200)
        self.assertEqual(role_res.json()['count'], 1)
        self.assertEqual(role_res.json()['team_members'][0]['name'], 'Miss. Kajal Chauhan')

    def test_team_member_detail_api_get(self):
        res = self.client.get(reverse('team_member_detail_api', args=[self.kajal.id]))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['team_member']['role'], 'Center Manager')

        inactive_res = self.client.get(reverse('team_member_detail_api', args=[self.inactive_member.id]))
        self.assertEqual(inactive_res.status_code, 404)

    def test_team_api_write_requires_superuser(self):
        list_url = reverse('team_members_api')
        detail_url = reverse('team_member_detail_api', args=[self.kajal.id])

        # Anonymous user blocked
        res = self.client.post(list_url, data=json.dumps({'name': 'X', 'role': 'Y'}), content_type='application/json')
        self.assertEqual(res.status_code, 403)

        # Non-superuser blocked
        self.client.force_login(self.regular_user)
        res = self.client.patch(detail_url, data=json.dumps({'role': 'Hacked'}), content_type='application/json')
        self.assertEqual(res.status_code, 403)

    def test_team_api_crud_as_superuser(self):
        self.client.force_login(self.superuser)
        list_url = reverse('team_members_api')

        # Validation error on missing fields
        bad_res = self.client.post(list_url, data=json.dumps({'name': 'Only Name'}), content_type='application/json')
        self.assertEqual(bad_res.status_code, 400)

        # Create
        create_res = self.client.post(
            list_url,
            data=json.dumps({
                'name': 'Miss. Priya Verma',
                'role': 'HR Coordinator',
                'qualification': 'MBA (HR)',
                'display_order': 4,
                'show_on_home': True,
            }),
            content_type='application/json',
        )
        self.assertEqual(create_res.status_code, 201)
        created = create_res.json()['team_member']
        self.assertEqual(created['name'], 'Miss. Priya Verma')

        # Update
        detail_url = reverse('team_member_detail_api', args=[created['id']])
        patch_res = self.client.patch(
            detail_url,
            data=json.dumps({'role': 'Senior HR Coordinator', 'display_order': 5}),
            content_type='application/json',
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()['team_member']['role'], 'Senior HR Coordinator')
        self.assertEqual(patch_res.json()['team_member']['display_order'], 5)

        # Delete
        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, 200)
        self.assertFalse(TeamMember.objects.filter(id=created['id']).exists())

    def test_admin_teammember_changelist_accessible_to_superuser(self):
        self.client.force_login(self.superuser)
        res = self.client.get(reverse('admin:core_teammember_changelist'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Miss. Kajal Chauhan')


class PopUpLeadValidationTests(TestCase):
    def setUp(self):
        self.submit_url = reverse('popup_lead_submit')

    def test_home_renders_compact_popup_with_validation_elements(self):
        res = self.client.get(reverse('home'))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        self.assertIn('popup-compact-dialog', html)
        self.assertNotIn('modal-dialog modal-dialog-centered modal-lg', html)
        for elem_id in ('popupNameError', 'popupPhoneError', 'popupEmailError', 'popupCityError'):
            self.assertIn(elem_id, html)

    def test_popup_lead_valid_submission(self):
        res = self.client.post(self.submit_url, {
            'name': 'Rahul Verma',
            'phone': '+919876543211',
            'email': 'rahul@example.com',
            'lead_type': 'job_seeking',
            'branch_or_stream': 'CSE / IT / BCA / MCA',
            'college_or_city': 'Lucknow',
        })
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['status'], 'success')
        lead = PopUpLead.objects.get()
        self.assertEqual(lead.phone, '9876543211')

    def test_popup_lead_rejects_invalid_inputs(self):
        invalid_cases = [
            {'name': '', 'phone': '9876543211'},
            {'name': 'A', 'phone': '9876543211'},
            {'name': '12345', 'phone': '9876543211'},
            {'name': 'Rahul Verma', 'phone': '9999999999'},
            {'name': 'Rahul Verma', 'phone': '9876543211', 'email': 'invalid-email'},
            {'name': 'Rahul Verma', 'phone': '9876543211', 'college_or_city': '1234'},
            {'name': 'Rahul Verma', 'phone': '9876543211', 'lead_type': 'unknown_type'},
        ]
        for payload in invalid_cases:
            res = self.client.post(self.submit_url, payload)
            self.assertEqual(res.status_code, 400, f"Expected 400 for payload {payload}")
            self.assertEqual(res.json()['status'], 'error')
        self.assertEqual(PopUpLead.objects.count(), 0)


class ManagingDirectorBackendTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='md_admin_test',
            email='md_admin@mauryatechnical.in',
            password='StrongPassword123!'
        )
        self.regular_user = User.objects.create_user(
            username='md_user_test',
            email='md_user@mauryatechnical.in',
            password='UserPassword123!'
        )
        # Migration 0017 seeds Mrs. Rupam Maurya automatically
        self.md = ManagingDirector.objects.first()

    def test_seeded_md_renders_on_home_and_hides_when_inactive(self):
        self.assertIsNotNone(self.md)
        self.assertEqual(self.md.name, 'Mrs. Rupam Maurya')

        res = self.client.get(reverse('home'))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        self.assertIn('id="md-leadership-section"', html)
        self.assertIn('Mrs. Rupam Maurya', html)

        self.md.is_active = False
        self.md.save()
        hidden_res = self.client.get(reverse('home'))
        self.assertEqual(hidden_res.status_code, 200)
        self.assertNotIn('id="md-leadership-section"', hidden_res.content.decode('utf-8'))

    def test_md_photo_src_prefers_uploaded_file_over_image_url(self):
        uploaded = SimpleUploadedFile('md_avatar.png', b'fake-png-bytes', content_type='image/png')
        md = ManagingDirector.objects.create(
            name='New Managing Director',
            photo=uploaded,
            image_url='/static/images/md_rupam_maurya.webp',
        )
        self.assertIn('/media/md_photos/md_avatar', md.photo_src)
        md.photo.delete(save=False)

    def test_md_api_public_read_and_superuser_crud(self):
        list_url = reverse('managing_director_api')
        res = self.client.get(list_url)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(data['managing_director']['name'], 'Mrs. Rupam Maurya')

        # Unauthenticated & regular user blocked from mutations
        self.assertEqual(self.client.post(list_url, data=json.dumps({'name': 'Test'}), content_type='application/json').status_code, 403)
        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.post(list_url, data=json.dumps({'name': 'Test'}), content_type='application/json').status_code, 403)

        # Superuser create, update, delete
        self.client.force_login(self.superuser)
        create_res = self.client.post(
            list_url,
            data=json.dumps({
                'name': 'Mrs. Ananya Maurya',
                'role_badge': 'Joint MD',
                'short_qualification': 'MBA, Ph.D',
                'role_highlights': ['Joint MD • Maurya Technical', 'Academic Strategy'],
                'display_order': 2,
            }),
            content_type='application/json',
        )
        self.assertEqual(create_res.status_code, 201)
        created = create_res.json()['managing_director']
        self.assertEqual(created['role_highlights'], ['Joint MD • Maurya Technical', 'Academic Strategy'])

        detail_url = reverse('managing_director_detail_api', args=[created['id']])
        patch_res = self.client.patch(
            detail_url,
            data=json.dumps({'short_experience': '10 Years Experience'}),
            content_type='application/json',
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()['managing_director']['short_experience'], '10 Years Experience')

        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, 200)
        self.assertFalse(ManagingDirector.objects.filter(id=created['id']).exists())

    def test_admin_managing_director_changelist_accessible_to_superuser(self):
        self.client.force_login(self.superuser)
        res = self.client.get(reverse('admin:core_managingdirector_changelist'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Mrs. Rupam Maurya')


class DirectorBackendTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='dir_admin_test',
            email='dir_admin@mauryatechnical.in',
            password='StrongPassword123!'
        )
        self.regular_user = User.objects.create_user(
            username='dir_user_test',
            email='dir_user@mauryatechnical.in',
            password='UserPassword123!'
        )
        # Migration 0020 seeds Vivek Kushawaha automatically
        self.director = Director.objects.first()

    def test_seeded_director_renders_on_home_and_hides_when_inactive(self):
        self.assertIsNotNone(self.director)
        self.assertEqual(self.director.name, 'Vivek Kushawaha')
        self.assertEqual(self.director.photo_src, '/static/images/director_vivek_kushawaha.webp')

        res = self.client.get(reverse('home'))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        self.assertIn('id="director-section"', html)
        self.assertIn('Vivek Kushawaha', html)
        self.assertIn('director_vivek_kushawaha.webp', html)

        self.director.is_active = False
        self.director.save()
        hidden_res = self.client.get(reverse('home'))
        self.assertEqual(hidden_res.status_code, 200)
        self.assertNotIn('id="director-section"', hidden_res.content.decode('utf-8'))

    def test_director_photo_src_prefers_uploaded_file_over_image_url(self):
        uploaded = SimpleUploadedFile('director_avatar.png', b'fake-png-bytes', content_type='image/png')
        director = Director.objects.create(
            name='New Director',
            photo=uploaded,
            image_url='/static/images/director_vivek_kushawaha.webp',
        )
        self.assertIn('/media/director_photos/director_avatar', director.photo_src)
        director.photo.delete(save=False)

    def test_director_api_public_read_and_superuser_crud(self):
        list_url = reverse('director_api')
        res = self.client.get(list_url)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(data['director']['name'], 'Vivek Kushawaha')
        self.assertEqual(len(data['director']['strategic_pillars']), 4)

        # Unauthenticated & regular user blocked from mutations
        self.assertEqual(self.client.post(list_url, data=json.dumps({'name': 'Test'}), content_type='application/json').status_code, 403)
        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.post(list_url, data=json.dumps({'name': 'Test'}), content_type='application/json').status_code, 403)

        # Superuser create, update, delete
        self.client.force_login(self.superuser)
        create_res = self.client.post(
            list_url,
            data=json.dumps({
                'name': 'Er. Vivek Kushawaha',
                'role_badge': 'Executive Director',
                'role_highlights': ['Executive Director', 'AI Mentor'],
                'strategic_pillars': [{'title': 'AI Labs', 'subtitle': 'Hands-on GenAI projects'}],
                'display_order': 2,
            }),
            content_type='application/json',
        )
        self.assertEqual(create_res.status_code, 201)
        created = create_res.json()['director']
        self.assertEqual(created['role_highlights'], ['Executive Director', 'AI Mentor'])
        self.assertEqual(created['strategic_pillars'], [{'title': 'AI Labs', 'subtitle': 'Hands-on GenAI projects'}])

        detail_url = reverse('director_detail_api', args=[created['id']])
        patch_res = self.client.patch(
            detail_url,
            data=json.dumps({'short_qualification': 'M.Tech, Ph.D'}),
            content_type='application/json',
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()['director']['short_qualification'], 'M.Tech, Ph.D')

        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, 200)
        self.assertFalse(Director.objects.filter(id=created['id']).exists())

    def test_admin_director_changelist_accessible_to_superuser(self):
        self.client.force_login(self.superuser)
        res = self.client.get(reverse('admin:core_director_changelist'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Vivek Kushawaha')


def _make_test_image_bytes(fmt='PNG', size=(80, 80), color=(220, 38, 38)):
    buf = io.BytesIO()
    Image.new('RGB', size, color=color).save(buf, format=fmt)
    return buf.getvalue()


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    OTP_EXPIRY_SECONDS=300,
    OTP_RESEND_COOLDOWN_SECONDS=60,
    OTP_MAX_ATTEMPTS=5,
    REGISTRATION_RATE_LIMIT_MAX=20,
)
class SecureRegistrationAndAuthTests(TestCase):
    def setUp(self):
        cache.clear()
        self.reg_url = reverse('registration')
        self.login_url = reverse('student_login')
        self.dashboard_url = reverse('student_dashboard')

    def tearDown(self):
        for r in Registration.objects.all():
            if r.photo:
                r.photo.delete(save=False)
        for p in PendingRegistration.objects.all():
            p.delete_with_file()
        for t in TempUploadedPhoto.objects.all():
            t.delete_with_file()

    def _extract_otp_from_outbox(self):
        self.assertGreater(len(mail.outbox), 0)
        body = mail.outbox[-1].body
        match = re.search(r'OTP CODE:\s*(\d{6})', body)
        self.assertIsNotNone(match, f"Could not find OTP in email body: {body}")
        return match.group(1)

    @patch('core.views.verify_recaptcha', return_value=True)
    def test_registration_rejects_invalid_and_disposable_emails(self, _mock_cap):
        for bad_email in ['not-an-email', 'user@mailinator.com', 'test@example.com', 'fake@gmail.com']:
            res = self.client.post(self.reg_url, {
                'reg_action': 'submit_step1',
                'full_name': 'Rohit Sharma',
                'phone': '9876543211',
                'email': bad_email,
                'password': 'Password123',
                'confirm_password': 'Password123',
            })
            self.assertEqual(res.status_code, 200)
            self.assertEqual(Registration.objects.count(), 0)
            self.assertEqual(PendingRegistration.objects.count(), 0)

    @patch('core.views.verify_recaptcha', return_value=True)
    def test_registration_rejects_invalid_indian_mobile_numbers(self, _mock_cap):
        for bad_phone in ['1234567890', '5123456789', '9999999999', '9876543210', '98765']:
            res = self.client.post(self.reg_url, {
                'reg_action': 'submit_step1',
                'full_name': 'Rohit Sharma',
                'phone': bad_phone,
                'email': 'rohit.sharma@gmail.com',
                'password': 'Password123',
                'confirm_password': 'Password123',
            })
            self.assertEqual(res.status_code, 200)
            self.assertEqual(Registration.objects.count(), 0)

    @patch('core.views.verify_recaptcha', return_value=True)
    def test_registration_prevents_duplicate_email_and_phone(self, _mock_cap):
        existing = Registration(
            full_name='Ankit Verma',
            email='ankit.verma@gmail.com',
            phone='9876512345',
            is_email_verified=True,
            is_active=True,
        )
        existing.set_password('Password123')
        existing.save()

        # Duplicate email
        res_email = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Another User',
            'phone': '9876598765',
            'email': 'ANKIT.VERMA@gmail.com',
            'password': 'Password123',
            'confirm_password': 'Password123',
        })
        self.assertContains(res_email, 'already registered')
        self.assertEqual(PendingRegistration.objects.count(), 0)

        # Duplicate phone
        res_phone = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Another User',
            'phone': '+91 9876512345',
            'email': 'newuser@gmail.com',
            'password': 'Password123',
            'confirm_password': 'Password123',
        })
        self.assertContains(res_phone, 'already registered')
        self.assertEqual(PendingRegistration.objects.count(), 0)

    @patch('core.views.verify_recaptcha', return_value=True)
    def test_two_step_otp_registration_and_login(self, _mock_cap):
        # Step 1: Submit valid form
        res1 = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Priya Tiwari',
            'phone': '9876543219',
            'email': 'priya.tiwari@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
        })
        self.assertEqual(res1.status_code, 200)
        # Account is NOT created yet until OTP verified
        self.assertEqual(Registration.objects.count(), 0)
        pending = PendingRegistration.objects.get(email='priya.tiwari@gmail.com')
        otp_code = self._extract_otp_from_outbox()

        # Unverified user cannot log in
        login_before = self.client.post(self.login_url, {
            'username': 'priya.tiwari@gmail.com',
            'password': 'StrongPass123',
        })
        self.assertEqual(login_before.status_code, 200)
        self.assertNotIn('student_id', self.client.session)

        # Wrong OTP increments attempts
        res_bad_otp = self.client.post(self.reg_url, {
            'reg_action': 'verify_otp',
            'pending_token': str(pending.token),
            'email_otp': '000000',
        })
        self.assertContains(res_bad_otp, 'Invalid Email OTP')
        pending.refresh_from_db()
        self.assertEqual(pending.email_otp_attempts, 1)

        # Valid OTP creates and activates student account
        res2 = self.client.post(self.reg_url, {
            'reg_action': 'verify_otp',
            'pending_token': str(pending.token),
            'email_otp': otp_code,
        })
        self.assertRedirects(res2, self.login_url)
        self.assertEqual(PendingRegistration.objects.count(), 0)
        student = Registration.objects.get(email='priya.tiwari@gmail.com')
        self.assertTrue(student.is_email_verified)
        self.assertTrue(student.is_active)
        self.assertTrue(student.password.startswith('pbkdf2_'))
        self.assertTrue(student.check_password('StrongPass123'))

        # Login succeeds after verification
        login_after = self.client.post(self.login_url, {
            'username': 'priya.tiwari@gmail.com',
            'password': 'StrongPass123',
        })
        self.assertRedirects(login_after, self.dashboard_url)
        self.assertEqual(self.client.session['student_id'], student.id)

    @patch('core.views.verify_recaptcha', return_value=True)
    def test_otp_expiration_cooldown_and_max_attempts(self, _mock_cap):
        self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Karan Singh',
            'phone': '9876543288',
            'email': 'karan.singh@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
        })
        pending = PendingRegistration.objects.get(email='karan.singh@gmail.com')
        otp_code = self._extract_otp_from_outbox()

        # Immediate resend blocked by 60s cooldown
        res_cooldown = self.client.post(self.reg_url, {
            'reg_action': 'resend_otp',
            'pending_token': str(pending.token),
        })
        self.assertContains(res_cooldown, 'Please wait')

        # Expired OTP rejected
        pending.email_otp_expires_at = timezone.now() - timedelta(seconds=10)
        pending.save(update_fields=['email_otp_expires_at'])
        res_exp = self.client.post(self.reg_url, {
            'reg_action': 'verify_otp',
            'pending_token': str(pending.token),
            'email_otp': otp_code,
        })
        self.assertContains(res_exp, 'expired')

        # Reset expiry & test max attempt lockout (5 wrong attempts)
        pending.email_otp_expires_at = timezone.now() + timedelta(minutes=5)
        pending.email_otp_attempts = 5
        pending.save(update_fields=['email_otp_expires_at', 'email_otp_attempts'])
        res_lock = self.client.post(self.reg_url, {
            'reg_action': 'verify_otp',
            'pending_token': str(pending.token),
            'email_otp': otp_code,
        })
        self.assertContains(res_lock, 'Maximum Email OTP attempts exceeded')
        self.assertEqual(Registration.objects.count(), 0)

    @patch('core.views.verify_recaptcha', return_value=True)
    def test_uploaded_image_preserved_across_validation_errors_and_rejects_malicious_file(self, _mock_cap):
        # Malicious fake PNG rejected
        bad_file = SimpleUploadedFile('evil.png', b'<?php echo "hack"; ?>', content_type='image/png')
        res_mal = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Neha Gupta',
            'phone': '9876543277',
            'email': 'neha.gupta@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
            'photo': bad_file,
        })
        self.assertContains(res_mal, 'Invalid image')
        self.assertEqual(TempUploadedPhoto.objects.count(), 0)

        # Valid PNG uploaded while another field (phone) fails validation -> photo MUST be preserved!
        valid_png = SimpleUploadedFile('avatar.png', _make_test_image_bytes('PNG'), content_type='image/png')
        res_err = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Neha Gupta',
            'phone': '9999999999',  # invalid dummy phone
            'email': 'neha.gupta@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
            'photo': valid_png,
        })
        html = res_err.content.decode('utf-8')
        # Single summary banner (no duplicate top alert)
        self.assertEqual(html.count('id="regValidationSummary"'), 1)
        self.assertIn('avatar.png', html)
        temp_photo = TempUploadedPhoto.objects.get()
        self.assertIn(str(temp_photo.token), html)

        # Resubmit with fixed phone WITHOUT re-uploading photo -> preserved photo moves to PendingRegistration & final Registration!
        res_ok = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Neha Gupta',
            'phone': '9876543277',
            'email': 'neha.gupta@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
            'temp_photo_token': str(temp_photo.token),
        })
        self.assertEqual(res_ok.status_code, 200)
        pending = PendingRegistration.objects.get(email='neha.gupta@gmail.com')
        self.assertTrue(bool(pending.temp_photo))
        otp_code = self._extract_otp_from_outbox()

        self.client.post(self.reg_url, {
            'reg_action': 'verify_otp',
            'pending_token': str(pending.token),
            'email_otp': otp_code,
        })
        student = Registration.objects.get(email='neha.gupta@gmail.com')
        self.assertTrue(bool(student.photo))
        self.assertIn('student_photos/', student.photo.name)

    def test_no_backdoor_login_and_password_reset_never_leaks_otp(self):
        student = Registration(
            full_name='Amit Kumar',
            email='amit.kumar@gmail.com',
            phone='9876543266',
            is_email_verified=True,
            is_active=True,
        )
        student.set_password('RealPass123')
        student.save()

        # Old demo 123456 backdoor must NEVER work
        res_backdoor = self.client.post(self.login_url, {
            'username': 'demo@student.com',
            'password': '123456',
        })
        self.assertEqual(res_backdoor.status_code, 200)
        self.assertNotIn('student_id', self.client.session)

        # Wrong password for real user must fail
        res_wrong = self.client.post(self.login_url, {
            'username': 'amit.kumar@gmail.com',
            'password': '123456',
        })
        self.assertEqual(res_wrong.status_code, 200)
        self.assertNotIn('student_id', self.client.session)

        # Password reset send_otp_api must NOT return 'otp' in JSON
        res_send = self.client.post(reverse('send_otp_api'), {'email': 'amit.kumar@gmail.com'})
        self.assertEqual(res_send.status_code, 200)
        payload = res_send.json()
        self.assertNotIn('otp', payload)

        otp_code = self._extract_otp_from_outbox()
        res_verify = self.client.post(reverse('verify_otp_api'), {
            'email': 'amit.kumar@gmail.com',
            'otp': otp_code,
            'new_password': 'NewStrongPass99',
        })
        self.assertEqual(res_verify.status_code, 200)
        student.refresh_from_db()
        self.assertTrue(student.check_password('NewStrongPass99'))

    def test_student_profile_update_validation_and_photo_replacement(self):
        student = Registration(
            full_name='Saurabh Mishra',
            email='saurabh.mishra@gmail.com',
            phone='9876543255',
            is_email_verified=True,
            is_active=True,
        )
        student.set_password('StrongPass123')
        student.save()

        # Login first
        self.client.post(self.login_url, {
            'username': 'saurabh.mishra@gmail.com',
            'password': 'StrongPass123',
        })

        # Reject invalid mobile number on profile update
        res_bad = self.client.post(self.dashboard_url, {
            'action': 'update_profile',
            'full_name': 'Saurabh Mishra',
            'phone': '9999999999',
            'whatsapp_number': '9876543255',
            'city': 'Lucknow',
        })
        self.assertContains(res_bad, 'Dummy phone number')
        student.refresh_from_db()
        self.assertEqual(student.phone, '9876543255')

        # Valid update with new profile photo; attempted email change must be ignored
        new_photo = SimpleUploadedFile('profile.jpg', _make_test_image_bytes('JPEG'), content_type='image/jpeg')
        res_ok = self.client.post(self.dashboard_url, {
            'action': 'update_profile',
            'full_name': 'Saurabh Kumar Mishra',
            'email': 'hacked@gmail.com',
            'phone': '9876543256',
            'whatsapp_number': '9876543256',
            'college': 'BBD Lucknow',
            'branch': 'CSE',
            'city': 'Lucknow',
            'photo': new_photo,
        })
        self.assertRedirects(res_ok, f"{self.dashboard_url}?tab=profile")
        student.refresh_from_db()
        self.assertEqual(student.full_name, 'Saurabh Kumar Mishra')
        self.assertEqual(student.email, 'saurabh.mishra@gmail.com')
        self.assertEqual(student.phone, '9876543256')
        self.assertTrue(bool(student.photo))

    def test_courses_dropdown_and_footer_social_ui(self):
        courses_res = self.client.get(reverse('courses'))
        self.assertEqual(courses_res.status_code, 200)
        html = courses_res.content.decode('utf-8')
        self.assertIn('<select id="mainDurationSelect" name="course_duration"', html)
        self.assertIn('<option value="" selected disabled>Choose Course Duration</option>', html)
        self.assertIn('6 Month Summer Training', html)
        self.assertIn('Internship', html)
        self.assertIn('6 Month Winter Training', html)
        self.assertIn('Apprenticeship', html)
        self.assertNotIn('id="initialPromptBox"', html)

        # Footer social links & copyright Admin Login consistent across pages; removed from navbar/login tabs
        for url_name in ('home', 'registration', 'student_login', 'faculty_login', 'courses'):
            page_res = self.client.get(reverse(url_name))
            self.assertEqual(page_res.status_code, 200)
            page_html = page_res.content.decode('utf-8')
            self.assertIn('class="footer-social-list', page_html)
            for cls_name in ('fsl-wa', 'fsl-yt', 'fsl-in', 'fsl-ig', 'fsl-fb'):
                self.assertIn(cls_name, page_html)
            self.assertIn('class="footer-copyright-admin-trigger"', page_html)
            self.assertIn('<a href="/admin/" class="footer-copyright-admin-trigger" aria-label="Admin Login">&copy;</a>', page_html)
            # Only the single copyright-symbol admin link should exist on public/login pages
            self.assertEqual(page_html.count('href="/admin/"'), 1)
            self.assertNotIn('Admin Login</span>', page_html)

    @patch('core.views.verify_recaptcha', return_value=True)
    @override_settings(REGISTRATION_RATE_LIMIT_MAX=2, REGISTRATION_RATE_LIMIT_WINDOW=900)
    def test_honeypot_rate_limiting_and_production_email_guard(self, _mock_cap):
        # Honeypot blocks automated spam silently without creating pending registration
        res_bot = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'website': 'http://spam.example',
            'full_name': 'Spam Bot',
            'phone': '9876543244',
            'email': 'spambot@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
        })
        self.assertEqual(res_bot.status_code, 200)
        self.assertEqual(PendingRegistration.objects.count(), 0)

        # Rate limit triggers after max attempts
        for idx in range(2):
            self.client.post(self.reg_url, {
                'reg_action': 'submit_step1',
                'full_name': f'User {idx}',
                'phone': f'987654324{idx}',
                'email': f'ratetest{idx}@gmail.com',
                'password': 'StrongPass123',
                'confirm_password': 'StrongPass123',
            })
        res_limited = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Rate Limited User',
            'phone': '9876543249',
            'email': 'ratelimited@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
        })
        self.assertContains(res_limited, 'Too many registration attempts')

    @patch('core.views.verify_recaptcha', return_value=True)
    @override_settings(DEBUG=False, EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend', EMAIL_HOST_PASSWORD='')
    def test_production_refuses_fake_otp_when_email_not_configured(self, _mock_cap):
        cache.clear()
        res = self.client.post(self.reg_url, {
            'reg_action': 'submit_step1',
            'full_name': 'Real Student',
            'phone': '9876543233',
            'email': 'realstudent@gmail.com',
            'password': 'StrongPass123',
            'confirm_password': 'StrongPass123',
        })
        self.assertContains(res, 'Email SMTP provider is not configured')
        self.assertEqual(PendingRegistration.objects.count(), 0)
        self.assertEqual(Registration.objects.count(), 0)


class OfferLetterAchievementBackendTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='offer_admin_test',
            email='offer_admin@mauryatechnical.in',
            password='StrongPassword123!'
        )
        self.regular_user = User.objects.create_user(
            username='offer_user_test',
            email='offer_user@mauryatechnical.in',
            password='UserPassword123!'
        )
        self.hidden_offer = OfferLetterAchievement.objects.create(
            name='Hidden Achiever',
            technology='Backend Python',
            college_name='Lucknow Engineering College',
            display_order=10,
            show_on_home=False,
            is_active=True,
        )
        self.inactive_offer = OfferLetterAchievement.objects.create(
            name='Inactive Achiever',
            technology='Java Full Stack',
            college_name='Old Polytechnic',
            display_order=11,
            show_on_home=True,
            is_active=False,
        )

    def test_home_view_renders_active_offer_letter_achievements(self):
        res = self.client.get(reverse('home'))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        self.assertIn('Offer Letter Achievements', html)
        self.assertIn('Annu Singh', html)
        self.assertIn('Kanti Pal', html)
        self.assertIn('Saloni Katara', html)
        self.assertNotIn('Inactive Achiever', html)
        self.assertLess(
            html.index('id="hr-leadership-section"'),
            html.index('id="offer-letter-achievements-section"'),
        )
        self.assertLess(
            html.index('id="offer-letter-achievements-section"'),
            html.index('id="our-team-section"'),
        )
        self.assertGreaterEqual(len(res.context['offer_letter_marquee_items']), 6)
        home_names = [item.name for item in res.context['offer_letter_achievements']]
        self.assertNotIn('Hidden Achiever', home_names)
        self.assertNotIn('Inactive Achiever', home_names)

    def test_offer_letters_page_renders_active_records(self):
        res = self.client.get(reverse('offer_letters'))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        self.assertIn('Offer Letter Achievements', html)
        self.assertIn('Hidden Achiever', html)
        self.assertIn('Lucknow Engineering College', html)
        self.assertNotIn('Inactive Achiever', html)

    def test_photo_src_prefers_uploaded_file_over_image_url(self):
        uploaded = SimpleUploadedFile('offer.png', b'fake-png-bytes', content_type='image/png')
        item = OfferLetterAchievement.objects.create(
            name='Uploaded Offer Student',
            technology='MERN Stack',
            college_name='BBD Lucknow',
            image_url='/static/images/fallback.png',
            photo=uploaded,
        )
        self.assertIn('/media/offer_letter_photos/offer', item.photo_src)
        item.photo.delete(save=False)

    def test_offer_letters_api_list_filters_and_detail(self):
        list_url = reverse('offer_letters_api')
        res = self.client.get(list_url)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(data['count'], 4)

        home_res = self.client.get(f'{list_url}?home_only=1')
        self.assertEqual(home_res.status_code, 200)
        self.assertEqual(home_res.json()['count'], 3)

        tech_res = self.client.get(f'{list_url}?technology=Backend')
        self.assertEqual(tech_res.status_code, 200)
        self.assertEqual(tech_res.json()['count'], 1)
        self.assertEqual(tech_res.json()['offer_letters'][0]['name'], 'Hidden Achiever')

        college_res = self.client.get(f'{list_url}?college=Lucknow Engineering')
        self.assertEqual(college_res.status_code, 200)
        self.assertEqual(college_res.json()['count'], 1)

        inactive_detail = self.client.get(reverse('offer_letter_detail_api', args=[self.inactive_offer.id]))
        self.assertEqual(inactive_detail.status_code, 404)

    def test_offer_letters_api_write_requires_superuser(self):
        list_url = reverse('offer_letters_api')
        detail_url = reverse('offer_letter_detail_api', args=[self.hidden_offer.id])

        anon_res = self.client.post(
            list_url,
            data=json.dumps({'name': 'X', 'technology': 'Python'}),
            content_type='application/json',
        )
        self.assertEqual(anon_res.status_code, 403)

        self.client.force_login(self.regular_user)
        user_res = self.client.patch(
            detail_url,
            data=json.dumps({'technology': 'Hacked'}),
            content_type='application/json',
        )
        self.assertEqual(user_res.status_code, 403)

    def test_offer_letters_api_crud_as_superuser(self):
        self.client.force_login(self.superuser)
        list_url = reverse('offer_letters_api')

        bad_res = self.client.post(list_url, data=json.dumps({'name': 'Only Name'}), content_type='application/json')
        self.assertEqual(bad_res.status_code, 400)

        create_res = self.client.post(
            list_url,
            data=json.dumps({
                'name': 'Riya Verma',
                'technology': 'Python with Django',
                'college_name': 'Integral University Lucknow',
                'display_order': 4,
                'show_on_home': True,
            }),
            content_type='application/json',
        )
        self.assertEqual(create_res.status_code, 201)
        created = create_res.json()['offer_letter']
        self.assertEqual(created['name'], 'Riya Verma')
        self.assertEqual(created['technology'], 'Python with Django')
        self.assertEqual(created['college_name'], 'Integral University Lucknow')

        detail_url = reverse('offer_letter_detail_api', args=[created['id']])
        patch_res = self.client.patch(
            detail_url,
            data=json.dumps({'technology': 'AI & Python', 'college_name': 'MGIMT Lucknow', 'display_order': 5}),
            content_type='application/json',
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()['offer_letter']['technology'], 'AI & Python')
        self.assertEqual(patch_res.json()['offer_letter']['college_name'], 'MGIMT Lucknow')
        self.assertEqual(patch_res.json()['offer_letter']['display_order'], 5)

        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, 200)
        self.assertFalse(OfferLetterAchievement.objects.filter(id=created['id']).exists())

    def test_admin_offerletterachievement_changelist_accessible_to_superuser(self):
        self.client.force_login(self.superuser)
        res = self.client.get(reverse('admin:core_offerletterachievement_changelist'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Annu Singh')


class LeadershipMediaPersistenceTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='media_admin',
            email='media_admin@mauryatechnical.in',
            password='StrongPassword123!'
        )
        self.director = Director.objects.first()
        self.md = ManagingDirector.objects.first()

    def _upload_via_admin(self, model_name, obj, filename):
        self.client.force_login(self.superuser)
        change_url = reverse(f'admin:core_{model_name}_change', args=[obj.id])
        # Fetch initial form data so required admin fields stay valid
        get_res = self.client.get(change_url)
        self.assertEqual(get_res.status_code, 200)

        img_bytes = _make_test_image_bytes('PNG', size=(64, 64), color=(180, 20, 20))
        uploaded = SimpleUploadedFile(filename, img_bytes, content_type='image/png')

        post_data = {
            'section_badge': obj.section_badge,
            'section_heading': obj.section_heading,
            'name': obj.name,
            'role_badge': obj.role_badge,
            'organization': obj.organization,
            'short_qualification': obj.short_qualification,
            'role_highlights': obj.role_highlights,
            'vision_quote': obj.vision_quote,
            'quote_attribution': obj.quote_attribution,
            'whatsapp_number': obj.whatsapp_number,
            'whatsapp_message': obj.whatsapp_message,
            'image_url': obj.image_url or '',
            'display_order': obj.display_order,
            'show_on_home': 'on' if obj.show_on_home else '',
            'is_active': 'on' if obj.is_active else '',
            'photo': uploaded,
        }
        if isinstance(obj, Director):
            post_data.update({
                'strategic_pillars': obj.strategic_pillars,
                'linkedin_url': obj.linkedin_url,
                'instagram_url': obj.instagram_url,
            })
        else:
            post_data.update({
                'qualification': obj.qualification,
                'short_experience': obj.short_experience,
                'experience': obj.experience,
                'call_number': obj.call_number,
            })

        res = self.client.post(change_url, data=post_data)
        self.assertEqual(res.status_code, 302)
        obj.refresh_from_db()
        return img_bytes

    def test_admin_photo_upload_for_director_and_md_serves_in_debug_false_and_without_disk(self):
        import os
        from django.conf import settings

        md_bytes = self._upload_via_admin('managingdirector', self.md, 'md_new_photo.png')
        dir_bytes = self._upload_via_admin('director', self.director, 'dir_new_photo.png')

        try:
            self.assertTrue(self.md.has_uploaded_photo)
            self.assertTrue(self.director.has_uploaded_photo)
            self.assertIn('/media/md_photos/', self.md.photo_src)
            self.assertIn('/media/director_photos/', self.director.photo_src)
            self.assertTrue(StoredMediaFile.objects.filter(name=self.md.photo.name).exists())
            self.assertTrue(StoredMediaFile.objects.filter(name=self.director.photo.name).exists())

            # Remove local disk copies to simulate serverless /tmp reset across containers
            for obj in (self.md, self.director):
                disk_path = os.path.join(str(settings.MEDIA_ROOT), obj.photo.name.replace('/', os.sep))
                if os.path.exists(disk_path):
                    os.remove(disk_path)

            with override_settings(DEBUG=False):
                md_img_res = self.client.get(self.md.photo_src)
                self.assertEqual(md_img_res.status_code, 200)
                self.assertEqual(md_img_res.content, md_bytes)

                dir_img_res = self.client.get(self.director.photo_src)
                self.assertEqual(dir_img_res.status_code, 200)
                self.assertEqual(dir_img_res.content, dir_bytes)

                home_res = self.client.get(reverse('home'))
                self.assertEqual(home_res.status_code, 200)
                html = home_res.content.decode('utf-8')
                self.assertIn(self.md.photo.url, html)
                self.assertIn(self.director.photo.url, html)

                md_list_res = self.client.get(reverse('admin:core_managingdirector_changelist'))
                self.assertContains(md_list_res, self.md.photo.url)

                dir_list_res = self.client.get(reverse('admin:core_director_changelist'))
                self.assertContains(dir_list_res, self.director.photo.url)
        finally:
            if self.md.photo:
                self.md.photo.delete(save=False)
            if self.director.photo:
                self.director.photo.delete(save=False)

    def test_missing_photo_falls_back_gracefully_and_temp_uploads_blocked(self):
        self.md.photo.name = 'md_photos/nonexistent_lost_file.png'
        self.md.save(update_fields=['photo'])

        self.assertFalse(self.md.has_uploaded_photo)
        self.assertEqual(self.md.photo_src, '/static/images/md_rupam_maurya.webp')

        home_res = self.client.get(reverse('home'))
        self.assertEqual(home_res.status_code, 200)
        self.assertNotIn('nonexistent_lost_file.png', home_res.content.decode('utf-8'))

        self.client.force_login(self.superuser)
        change_res = self.client.get(reverse('admin:core_managingdirector_change', args=[self.md.id]))
        self.assertEqual(change_res.status_code, 200)
        self.assertContains(change_res, 'Re-upload photo below to save it permanently')

        # Private temp_uploads must not be publicly served via /media/
        StoredMediaFile.objects.create(
            name='temp_uploads/secret.png',
            content_type='image/png',
            size=4,
            data=b'1234',
        )
        blocked_res = self.client.get('/media/temp_uploads/secret.png')
        self.assertEqual(blocked_res.status_code, 404)


class VerifyCertificatePrintTests(TestCase):
    def setUp(self):
        self.cert = Certificate.objects.create(
            serial_no='26604',
            certificate_number='MT-2026-1002',
            student_name='Priya Sharma',
            course_name='Full Stack Web Development',
            training_duration='45 Days Winter Training',
            issue_date='2026-01-20',
            grade='A',
            is_completed=True,
            is_valid=True,
        )

    def test_verify_certificate_includes_clean_print_styles_and_letterhead(self):
        response = self.client.get(reverse('verify_certificate'), {'certificate_number': 'MT-2026-1002'})
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('PRIYA SHARMA', html)
        self.assertIn('FULL STACK WEB DEVELOPMENT', html)
        self.assertIn('45 DAYS WINTER TRAINING', html)
        self.assertIn('SUMMER INTERNSHIP PROGRAM', html)
        self.assertIn('INDUSTRIAL TRAINING CERTIFICATE', html)
        self.assertIn('THIS CERTIFICATE IS PRESENTED TO', html)
        self.assertIn('Reg. No. U85490UP2024PTC206711', html)
        self.assertIn('blue-pen-text', html)
        self.assertIn('Caveat', html)
        self.assertIn('text-transform: uppercase', html)
        self.assertIn('@media print', html)
        self.assertIn('A4 landscape', html)
        self.assertIn('cert-sheet', html)
        self.assertIn('.floating-bottom-left', html)
        self.assertIn('.maurya-chatbot-wrapper', html)
        self.assertIn('d-print-none', html)


class TestPortalWorkflowTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='exam_admin',
            email='examadmin@mauryatechnical.in',
            password='AdminPassword123!',
        )
        self.regular_user = User.objects.create_user(
            username='normal_user',
            email='normal@mauryatechnical.in',
            password='NormalPassword123!',
        )

        self.student = Registration.objects.create(
            full_name='Rahul Verma',
            email='rahul.verma@example.com',
            phone='9876543210',
            is_email_verified=True,
            is_phone_verified=True,
            is_active=True,
        )
        self.student.set_password('StudentPass123!')
        self.student.save()

        self.other_student = Registration.objects.create(
            full_name='Anjali Singh',
            email='anjali.singh@example.com',
            phone='9876543211',
            is_email_verified=True,
            is_phone_verified=True,
            is_active=True,
        )
        self.other_student.set_password('OtherPass123!')
        self.other_student.save()

        self.cat_python = TestCategory.objects.create(
            name='Python Developer Test',
            icon_class='fab fa-python',
            display_order=1,
            is_active=True,
        )
        self.cat_aptitude = TestCategory.objects.create(
            name='Aptitude Test',
            icon_class='fas fa-brain',
            display_order=2,
            is_active=True,
        )

        self.published_test = Test.objects.create(
            category=self.cat_python,
            title='Python Django Backend Assessment',
            short_description='Evaluate core Python and Django ORM knowledge.',
            eligibility='B.Tech / Polytechnic / BCA / Fresher',
            duration_minutes=30,
            passing_percentage='50.00',
            enable_negative_marking=True,
            negative_marks_per_wrong='0.50',
            allow_multiple_attempts=False,
            show_result_details=True,
            is_published=True,
            is_active=True,
        )

        self.draft_test = Test.objects.create(
            category=self.cat_aptitude,
            title='Hidden Draft Aptitude Test',
            short_description='Not yet published.',
            duration_minutes=20,
            is_published=False,
            is_active=True,
        )

        # Q1: MCQ (4 marks)
        self.q1 = Question.objects.create(
            test=self.published_test,
            question_type='mcq',
            question_text='Which keyword defines a function in Python?',
            marks='4.00',
            explanation='SECRET_EXPLANATION_DEF_KEYWORD',
            order=1,
        )
        self.q1_opt1 = AnswerOption.objects.create(question=self.q1, option_text='func', is_correct=False, order=1)
        self.q1_opt2 = AnswerOption.objects.create(question=self.q1, option_text='def', is_correct=True, order=2)
        self.q1_opt3 = AnswerOption.objects.create(question=self.q1, option_text='function', is_correct=False, order=3)
        self.q1_opt4 = AnswerOption.objects.create(question=self.q1, option_text='define', is_correct=False, order=4)

        # Q2: True/False (2 marks)
        self.q2 = Question.objects.create(
            test=self.published_test,
            question_type='true_false',
            question_text='Django follows the MVT architectural pattern.',
            marks='2.00',
            explanation='Django uses Model-View-Template.',
            order=2,
        )
        self.q2_true = AnswerOption.objects.create(question=self.q2, option_text='True', is_correct=True, order=1)
        self.q2_false = AnswerOption.objects.create(question=self.q2, option_text='False', is_correct=False, order=2)

        # Q3: Text-based (2 marks)
        self.q3 = Question.objects.create(
            test=self.published_test,
            question_type='text',
            question_text='Which Django management command starts the local dev server?',
            marks='2.00',
            expected_answer='runserver||python manage.py runserver',
            explanation='Use python manage.py runserver.',
            order=3,
        )

        # Q4: Coding (2 marks)
        self.q4 = Question.objects.create(
            test=self.published_test,
            question_type='coding',
            question_text='Write a Python expression to return the length of list nums.',
            code_snippet='nums = [1, 2, 3]',
            marks='2.00',
            expected_answer='len(nums)',
            explanation='len(nums) returns the number of elements.',
            order=4,
        )

    def _login_student(self, email='rahul.verma@example.com', password='StudentPass123!'):
        return self.client.post(reverse('student_login'), {
            'username': email,
            'password': password,
        })

    def test_navbar_and_test_portal_public_catalog_and_security(self):
        home_res = self.client.get(reverse('home'))
        self.assertEqual(home_res.status_code, 200)
        self.assertIn(reverse('test_portal'), home_res.content.decode('utf-8'))

        res = self.client.get(reverse('test_portal'))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode('utf-8')
        self.assertIn('TEST YOUR SKILLS', html)
        self.assertIn('Evaluate Your Knowledge. Improve Your Skills. Prepare for Your Career.', html)
        self.assertIn('Python Developer Test', html)
        self.assertIn('Python Django Backend Assessment', html)
        self.assertIn('B.Tech / Polytechnic / BCA / Fresher', html)
        # Unpublished test and secret answer data must never be exposed
        self.assertNotIn('Hidden Draft Aptitude Test', html)
        self.assertNotIn('SECRET_EXPLANATION_DEF_KEYWORD', html)
        self.assertNotIn('expected_answer', html)
        self.assertNotIn('"is_correct"', html)

        # Category filter works dynamically
        filtered = self.client.get(reverse('test_portal'), {'category': self.cat_aptitude.slug})
        self.assertEqual(filtered.status_code, 200)
        self.assertNotIn('Python Django Backend Assessment', filtered.content.decode('utf-8'))

    def test_unauthenticated_start_blocked_and_student_login_next_redirect(self):
        start_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.published_test.id}),
            content_type='application/json',
        )
        self.assertEqual(start_res.status_code, 401)
        self.assertEqual(start_res.json()['code'], 'auth_required')

        login_res = self.client.post(
            f"{reverse('student_login')}?next={reverse('test_portal')}",
            {'username': 'rahul.verma@example.com', 'password': 'StudentPass123!', 'next': reverse('test_portal')},
        )
        self.assertRedirects(login_res, reverse('test_portal'))

    def test_complete_student_test_submission_grading_and_duplicate_prevention(self):
        self._login_student()

        # Unpublished test cannot be started
        draft_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.draft_test.id}),
            content_type='application/json',
        )
        self.assertEqual(draft_res.status_code, 404)

        # Start published test
        start_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.published_test.id}),
            content_type='application/json',
        )
        self.assertEqual(start_res.status_code, 200)
        payload = start_res.json()
        self.assertEqual(payload['status'], 'success')
        self.assertEqual(len(payload['questions']), 4)

        # Verify correct answers & explanations are NOT leaked in start payload
        raw_start = start_res.content.decode('utf-8')
        self.assertNotIn('is_correct', raw_start)
        self.assertNotIn('expected_answer', raw_start)
        self.assertNotIn('SECRET_EXPLANATION_DEF_KEYWORD', raw_start)

        attempt_token = payload['attempt_token']

        # Save one answer mid-test
        save_res = self.client.post(
            reverse('test_save_answer_api'),
            data=json.dumps({
                'attempt_token': attempt_token,
                'question_id': self.q1.id,
                'selected_option_id': self.q1_opt2.id,
            }),
            content_type='application/json',
        )
        self.assertEqual(save_res.status_code, 200)

        # Another student cannot hijack this attempt
        self.client.post(reverse('student_logout'))
        self._login_student('anjali.singh@example.com', 'OtherPass123!')
        hijack_res = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({'attempt_token': attempt_token, 'answers': {}}),
            content_type='application/json',
        )
        self.assertEqual(hijack_res.status_code, 403)

        # Log back in as Rahul and submit:
        # Q1 correct (+4), Q2 wrong (-0.5), Q3 correct (+2), Q4 unattempted (0) -> 5.5 / 10 = 55% (PASS)
        self.client.post(reverse('student_logout'))
        self._login_student()
        submit_res = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({
                'attempt_token': attempt_token,
                'answers': {
                    str(self.q1.id): {'selected_option_id': self.q1_opt2.id},
                    str(self.q2.id): {'selected_option_id': self.q2_false.id},
                    str(self.q3.id): {'text_answer': '  RUNSERVER '},
                },
            }),
            content_type='application/json',
        )
        self.assertEqual(submit_res.status_code, 200)
        res_data = submit_res.json()['result']
        self.assertEqual(res_data['student_name'], 'Rahul Verma')
        self.assertEqual(res_data['test_name'], 'Python Django Backend Assessment')
        self.assertEqual(res_data['total_questions'], 4)
        self.assertEqual(res_data['correct_answers'], 2)
        self.assertEqual(res_data['wrong_answers'], 1)
        self.assertEqual(res_data['unattempted_questions'], 1)
        self.assertEqual(res_data['total_marks'], 10.0)
        self.assertEqual(res_data['obtained_marks'], 5.5)
        self.assertEqual(res_data['negative_marks_deducted'], 0.5)
        self.assertEqual(res_data['percentage'], 55.0)
        self.assertTrue(res_data['passed'])
        self.assertEqual(res_data['status_label'], 'PASS')
        self.assertEqual(len(res_data['review']), 4)

        # Verify DB persistence
        self.assertEqual(TestResult.objects.filter(student=self.student, test=self.published_test).count(), 1)
        self.assertEqual(StudentAnswer.objects.filter(attempt__attempt_token=attempt_token).count(), 3)

        # Duplicate submission blocked
        dup_res = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({'attempt_token': attempt_token, 'answers': {}}),
            content_type='application/json',
        )
        self.assertEqual(dup_res.status_code, 409)
        self.assertEqual(TestResult.objects.filter(student=self.student, test=self.published_test).count(), 1)

        # Retake blocked when allow_multiple_attempts=False
        retake_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.published_test.id}),
            content_type='application/json',
        )
        self.assertEqual(retake_res.status_code, 409)
        self.assertEqual(retake_res.json()['code'], 'already_attempted')

    def test_server_duration_expiry_rejects_late_tampered_answers(self):
        self._login_student()
        start_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.published_test.id}),
            content_type='application/json',
        )
        attempt_token = start_res.json()['attempt_token']

        # Force attempt expiry > 15s in the past
        attempt = TestAttempt.objects.get(attempt_token=attempt_token)
        attempt.started_at = timezone.now() - timedelta(minutes=35)
        attempt.expires_at = timezone.now() - timedelta(minutes=5)
        attempt.save(update_fields=['started_at', 'expires_at'])

        late_submit = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({
                'attempt_token': attempt_token,
                'answers': {
                    str(self.q1.id): {'selected_option_id': self.q1_opt2.id},
                    str(self.q4.id): {'text_answer': 'len(nums)'},
                },
            }),
            content_type='application/json',
        )
        self.assertEqual(late_submit.status_code, 200)
        body = late_submit.json()
        self.assertTrue(body['time_expired'])
        self.assertEqual(body['result']['attempt_status'], 'expired')
        # Unsaved late answers must NOT be counted
        self.assertEqual(body['result']['correct_answers'], 0)
        self.assertEqual(body['result']['obtained_marks'], 0.0)
        self.assertFalse(body['result']['passed'])

    def test_django_admin_test_management_permissions(self):
        self.client.force_login(self.regular_user)
        for model_name in ['testcategory', 'test', 'question', 'answeroption', 'testattempt', 'studentanswer', 'testresult']:
            res = self.client.get(reverse(f'admin:core_{model_name}_changelist'))
            self.assertNotEqual(res.status_code, 200)

        self.client.force_login(self.superuser)
        for model_name in ['testcategory', 'test', 'question', 'answeroption', 'testattempt', 'studentanswer', 'testresult']:
            res = self.client.get(reverse(f'admin:core_{model_name}_changelist'))
            self.assertEqual(res.status_code, 200)

    def test_coding_evaluation_result_api_and_csrf_enforcement(self):
        # Allow multiple attempts to test coding question & result API
        self.published_test.allow_multiple_attempts = True
        self.published_test.save(update_fields=['allow_multiple_attempts'])

        self._login_student()
        start_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.published_test.id}),
            content_type='application/json',
        )
        self.assertEqual(start_res.status_code, 200)
        attempt_token = start_res.json()['attempt_token']

        # Submit coding answer with whitespace/newline variations
        submit_res = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({
                'attempt_token': attempt_token,
                'answers': {
                    str(self.q1.id): {'selected_option_id': self.q1_opt2.id},
                    str(self.q2.id): {'selected_option_id': self.q2_true.id},
                    str(self.q3.id): {'text_answer': 'python manage.py runserver'},
                    str(self.q4.id): {'text_answer': '\n  len(nums)  \n'},
                },
            }),
            content_type='application/json',
        )
        self.assertEqual(submit_res.status_code, 200)
        res_data = submit_res.json()['result']
        self.assertEqual(res_data['correct_answers'], 4)
        self.assertEqual(res_data['obtained_marks'], 10.0)
        self.assertEqual(res_data['percentage'], 100.0)
        self.assertTrue(res_data['passed'])

        # Result API works for owner and blocks other students
        result_res = self.client.get(reverse('test_result_api', args=[attempt_token]))
        self.assertEqual(result_res.status_code, 200)
        self.assertEqual(result_res.json()['result']['obtained_marks'], 10.0)

        self.client.post(reverse('student_logout'))
        self._login_student('anjali.singh@example.com', 'OtherPass123!')
        forbidden_res = self.client.get(reverse('test_result_api', args=[attempt_token]))
        self.assertEqual(forbidden_res.status_code, 403)

        # CSRF checks are enforced on API POST endpoints
        from django.test import Client
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_res = csrf_client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.published_test.id}),
            content_type='application/json',
        )
        self.assertEqual(csrf_res.status_code, 403)


class OnlineSkillTestFullJourneyTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.superuser = User.objects.create_superuser(
            username='skill_admin',
            email='skilladmin@mauryatechnical.in',
            password='StrongAdminPassword123!',
        )
        self.seeded_test = Test.objects.get(slug='web-development-skill-assessment')

    def test_seeded_subjects_and_30_mcq_questions(self):
        for slug in ('html', 'css', 'javascript'):
            self.assertTrue(TestSubject.objects.filter(slug=slug, is_active=True).exists())

        self.assertEqual(self.seeded_test.questions.filter(is_active=True).count(), 30)
        for slug in ('html', 'css', 'javascript'):
            qs = self.seeded_test.questions.filter(subject__slug=slug, is_active=True)
            self.assertEqual(qs.count(), 10, f"Expected 10 questions for {slug}")
            for q in qs:
                self.assertEqual(q.options.count(), 4)
                self.assertEqual(q.options.filter(is_correct=True).count(), 1)

    def test_homepage_visibility_toggle_preserves_existing_results_and_certificates(self):
        # Active test appears on homepage
        home_res = self.client.get(reverse('home'))
        self.assertEqual(home_res.status_code, 200)
        html = home_res.content.decode('utf-8')
        self.assertIn('Online Skill Test &amp; Assessment', html)
        self.assertIn('Test Your Technical Knowledge, Check Your Skills and Get Your Certificate.', html)
        self.assertIn('Start Your Test', html)

        # Complete a passing attempt while active
        info_res = self.client.post(
            reverse('test_student_info_api'),
            data=json.dumps({
                'full_name': 'Aarav Sharma',
                'father_name': 'Rajesh Sharma',
                'college_name': 'Lucknow Institute of Technology',
                'university_name': 'AKTU Lucknow',
                'course_branch': 'B.Tech CSE',
                'year_semester': '3rd Year / 6th Sem',
                'email': 'aarav.sharma@gmail.com',
                'mobile_number': '9839123456',
            }),
            content_type='application/json',
        )
        self.assertEqual(info_res.status_code, 200)

        start_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.seeded_test.id}),
            content_type='application/json',
        )
        self.assertEqual(start_res.status_code, 200)
        attempt_token = start_res.json()['attempt_token']

        # Answer first 15 questions correctly -> 50% (PASS)
        answers_payload = {}
        for q in self.seeded_test.questions.order_by('order')[:15]:
            correct_opt = q.options.get(is_correct=True)
            answers_payload[str(q.id)] = {'selected_option_id': correct_opt.id}

        submit_res = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({'attempt_token': attempt_token, 'answers': answers_payload}),
            content_type='application/json',
        )
        self.assertEqual(submit_res.status_code, 200)
        res_json = submit_res.json()['result']
        self.assertTrue(res_json['passed'])
        self.assertIsNotNone(res_json['certificate'])
        cert_id = res_json['certificate']['certificate_id']

        # Deactivate test from Admin
        self.seeded_test.is_active = False
        self.seeded_test.save(update_fields=['is_active'])

        # Homepage hides section when no active home skill tests remain
        home_after = self.client.get(reverse('home'))
        self.assertEqual(home_after.status_code, 200)
        self.assertNotIn('id="online-skill-test-section"', home_after.content.decode('utf-8'))

        # New students cannot start deactivated test
        blocked_start = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.seeded_test.id}),
            content_type='application/json',
        )
        self.assertEqual(blocked_start.status_code, 404)

        # Previously submitted result, PDF, and public verification remain safe and accessible
        stored_res = self.client.get(reverse('test_result_api', args=[attempt_token]))
        self.assertEqual(stored_res.status_code, 200)
        pdf_res = self.client.get(reverse('skill_certificate_pdf', args=[cert_id]))
        self.assertEqual(pdf_res.status_code, 200)
        self.assertTrue(pdf_res.content.startswith(b'%PDF'))

        verify_res = self.client.get(reverse('verify_certificate'), {'certificate_number': cert_id})
        self.assertEqual(verify_res.status_code, 200)
        self.assertIn('AARAV SHARMA', verify_res.content.decode('utf-8'))
        self.assertIn('LUCKNOW INSTITUTE OF TECHNOLOGY', verify_res.content.decode('utf-8'))

        direct_verify = self.client.get(reverse('verify_skill_certificate_direct', args=[cert_id]))
        self.assertEqual(direct_verify.status_code, 200)
        self.assertIn(cert_id, direct_verify.content.decode('utf-8'))

    def test_student_info_validation_and_fail_receives_no_certificate(self):
        # Empty / invalid email / invalid phone rejected
        bad_res = self.client.post(
            reverse('test_student_info_api'),
            data=json.dumps({
                'full_name': '',
                'father_name': 'Rajesh',
                'college_name': 'College',
                'university_name': 'AKTU',
                'course_branch': 'CSE',
                'year_semester': '6th',
                'email': 'bad-email',
                'mobile_number': '9999999999',
            }),
            content_type='application/json',
        )
        self.assertEqual(bad_res.status_code, 400)
        self.assertIn('errors', bad_res.json())

        # Valid 7-field submission (without university_name)
        ok_res = self.client.post(
            reverse('test_student_info_api'),
            data=json.dumps({
                'full_name': 'Priya Tiwari',
                'father_name': 'Suresh Tiwari',
                'college_name': 'Government Polytechnic Lucknow',
                'course_branch': 'Polytechnic IT',
                'year_semester': '3rd Year',
                'email': 'priya.tiwari@gmail.com',
                'mobile_number': '9839654321',
            }),
            content_type='application/json',
        )
        self.assertEqual(ok_res.status_code, 200)
        self.assertEqual(StudentProfile.objects.filter(email='priya.tiwari@gmail.com').count(), 1)

        # Start and fail (only 3 correct = 10% < 40%)
        start_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.seeded_test.id}),
            content_type='application/json',
        )
        attempt_token = start_res.json()['attempt_token']
        answers_payload = {}
        for q in self.seeded_test.questions.order_by('order')[:3]:
            answers_payload[str(q.id)] = {'selected_option_id': q.options.get(is_correct=True).id}

        submit_res = self.client.post(
            reverse('test_submit_api'),
            data=json.dumps({'attempt_token': attempt_token, 'answers': answers_payload}),
            content_type='application/json',
        )
        self.assertEqual(submit_res.status_code, 200)
        res_json = submit_res.json()['result']
        self.assertFalse(res_json['passed'])
        self.assertIsNone(res_json['certificate'])
        self.assertEqual(SkillTestCertificate.objects.filter(student_name='Priya Tiwari').count(), 0)

    def test_admin_csv_export_and_new_models_accessible(self):
        self.client.force_login(self.superuser)
        for model_name in ['testsubject', 'studentprofile', 'skilltestcertificate']:
            res = self.client.get(reverse(f'admin:core_{model_name}_changelist'))
            self.assertEqual(res.status_code, 200)

        # Test CSV export action on TestResult
        prof = StudentProfile.objects.create(
            full_name='Rohit Kumar',
            father_name='Mahesh Kumar',
            college_name='BBD Lucknow',
            university_name='AKTU',
            course_branch='B.Tech CSE',
            year_semester='4th Year',
            email='rohit.kumar@gmail.com',
            mobile_number='9839001122',
        )
        att = TestAttempt.objects.create(
            test=self.seeded_test,
            student_profile=prof,
            student_name=prof.full_name,
            student_email=prof.email,
            expires_at=timezone.now() + timedelta(minutes=30),
        )
        tr = TestResult.objects.create(
            attempt=att,
            test=self.seeded_test,
            student_profile=prof,
            student_name=prof.full_name,
            student_email=prof.email,
            total_questions=30,
            correct_answers=24,
            wrong_answers=6,
            unattempted_questions=0,
            total_marks='30.00',
            obtained_marks='24.00',
            percentage='80.00',
            passed=True,
        )
        export_res = self.client.post(
            reverse('admin:core_testresult_changelist'),
            {'action': 'export_results_csv', '_selected_action': [str(tr.id)]},
        )
        self.assertEqual(export_res.status_code, 200)
        self.assertIn('text/csv', export_res['Content-Type'])
        self.assertIn('Rohit Kumar', export_res.content.decode('utf-8-sig'))

    def test_admin_active_and_non_active_live_toggle(self):
        # Non-admin user cannot hit admin active/non-active toggle endpoints
        regular_user = get_user_model().objects.create_user(
            username='student_no_admin',
            email='no_admin@example.com',
            password='UserPassword123!',
        )
        self.client.force_login(regular_user)
        unauth_res = self.client.get(reverse('admin:test_set_deactive', args=[self.seeded_test.id]))
        self.assertEqual(unauth_res.status_code, 302)
        self.seeded_test.refresh_from_db()
        self.assertTrue(self.seeded_test.is_active)
        self.assertTrue(self.seeded_test.is_published)

        # Superuser sees Active / Non-Active buttons in TestAdmin changelist
        self.client.force_login(self.superuser)
        changelist_res = self.client.get(reverse('admin:core_test_changelist'))
        self.assertEqual(changelist_res.status_code, 200)
        changelist_html = changelist_res.content.decode('utf-8')
        self.assertIn(reverse('admin:test_set_active', args=[self.seeded_test.id]), changelist_html)
        self.assertIn(reverse('admin:test_set_deactive', args=[self.seeded_test.id]), changelist_html)

        # Clicking Non-Active takes the exam offline
        deact_res = self.client.get(reverse('admin:test_set_deactive', args=[self.seeded_test.id]))
        self.assertRedirects(deact_res, reverse('admin:core_test_changelist'))
        self.seeded_test.refresh_from_db()
        self.assertFalse(self.seeded_test.is_active)
        self.assertFalse(self.seeded_test.is_published)

        from django.utils.html import escape
        portal_off = self.client.get(reverse('test_portal'))
        self.assertNotIn(escape(self.seeded_test.title), portal_off.content.decode('utf-8'))

        self.client.post(
            reverse('test_student_info_api'),
            data=json.dumps({
                'full_name': 'Neha Verma',
                'father_name': 'Anil Verma',
                'college_name': 'IET Lucknow',
                'university_name': 'AKTU',
                'course_branch': 'B.Tech CSE',
                'year_semester': '3rd Year',
                'email': 'neha.verma@example.com',
                'mobile_number': '9839112233',
            }),
            content_type='application/json',
        )
        blocked_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.seeded_test.id}),
            content_type='application/json',
        )
        self.assertEqual(blocked_res.status_code, 404)

        # Clicking Active from change page makes the exam live again
        act_res = self.client.get(
            reverse('admin:test_set_active', args=[self.seeded_test.id]) + '?from=change'
        )
        self.assertRedirects(act_res, reverse('admin:core_test_change', args=[self.seeded_test.id]))
        self.seeded_test.refresh_from_db()
        self.assertTrue(self.seeded_test.is_active)
        self.assertTrue(self.seeded_test.is_published)

        portal_on = self.client.get(reverse('test_portal'))
        self.assertIn(escape(self.seeded_test.title), portal_on.content.decode('utf-8'))

        started_res = self.client.post(
            reverse('test_start_api'),
            data=json.dumps({'test_id': self.seeded_test.id}),
            content_type='application/json',
        )
        self.assertEqual(started_res.status_code, 200)





