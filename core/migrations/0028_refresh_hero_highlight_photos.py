from django.db import migrations


DIVERSE_PHOTOS = [
    {
        'title': 'Team & Trainee Discussion',
        'caption': 'Live project mentoring & collaborative training session - Maurya Technical',
        'image_url': '/static/images/campus_team_meeting.webp',
        'display_order': 1,
    },
    {
        'title': 'Faculty & Trainees Outing',
        'caption': 'Our students and mentors together - Maurya Technical Private Limited',
        'image_url': '/static/images/maurya_event_2.webp',
        'display_order': 2,
    },
    {
        'title': 'Live Workshop & Seminar',
        'caption': 'Students attending interactive technical seminar & training session',
        'image_url': '/static/images/job_fair_conference_hall.webp',
        'display_order': 3,
    },
    {
        'title': 'Technical Job Fair Desk',
        'caption': 'Placement & interview guidance desk at Maurya Technical Job Fair',
        'image_url': '/static/images/job_fair_desk.webp',
        'display_order': 4,
    },
    {
        'title': 'Collaboration Inauguration',
        'caption': 'Leadership & faculty team during event inauguration',
        'image_url': '/static/images/job_fair_inauguration.webp',
        'display_order': 5,
    },
    {
        'title': 'College Delegates Welcome',
        'caption': 'Welcoming esteemed college partners & students',
        'image_url': '/static/images/job_fair_guest_welcome.webp',
        'display_order': 6,
    },
    {
        'title': 'High-Tech Practical Lab',
        'caption': 'Hands-on computer lab for Python, Full-Stack & CAD training',
        'image_url': '/static/images/campus_computer_lab.webp',
        'display_order': 7,
    },
    {
        'title': 'Floral Welcome Moment',
        'caption': 'Warm welcome celebration at Maurya Technical',
        'image_url': '/static/images/maurya_event_16.webp',
        'display_order': 8,
    },
    {
        'title': 'Trophy & Honor Award',
        'caption': 'Recognizing outstanding student achievement',
        'image_url': '/static/images/maurya_event_1.webp',
        'display_order': 9,
    },
    {
        'title': 'Industrial Certification',
        'caption': 'Awarding MSME-registered industrial training certificates',
        'image_url': '/static/images/maurya_event_19.webp',
        'display_order': 10,
    },
]


def refresh_hero_photos(apps, schema_editor):
    HeroHighlightPhoto = apps.get_model('core', 'HeroHighlightPhoto')
    # Replace only the old 0027 default titles so admin-uploaded photos are never touched
    old_seed_titles = [
        'Web & CAD Project Showcase',
        'Trainee Felicitation',
        'Farewell Ceremony 2026',
        'Annual Celebration',
    ]
    HeroHighlightPhoto.objects.filter(title__in=old_seed_titles, photo='').delete()

    for item in DIVERSE_PHOTOS:
        HeroHighlightPhoto.objects.update_or_create(
            title=item['title'],
            defaults={
                'caption': item['caption'],
                'image_url': item['image_url'],
                'display_order': item['display_order'],
                'is_active': True,
            },
        )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0027_seed_hero_highlight_photos'),
    ]

    operations = [
        migrations.RunPython(refresh_hero_photos, noop_reverse),
    ]
