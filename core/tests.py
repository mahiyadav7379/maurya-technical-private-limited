import json
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import TeamMember, PopUpLead, ManagingDirector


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
