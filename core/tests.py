import json
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import TeamMember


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
