from django.db import migrations


SEED_PHOTOS = [
    {
        'title': 'Team & Trainee Discussion',
        'caption': 'Live project mentoring & collaborative training session - Maurya Technical',
        'image_url': '/static/images/campus_team_meeting.webp',
        'display_order': 1,
    },
    {
        'title': 'Web & CAD Project Showcase',
        'caption': 'Students presenting live industrial training projects',
        'image_url': '/static/images/maurya_event_14.webp',
        'display_order': 2,
    },
    {
        'title': 'Trainee Felicitation',
        'caption': 'Awarding top-performing industrial trainees at Maurya Technical',
        'image_url': '/static/images/maurya_event_15.webp',
        'display_order': 3,
    },
    {
        'title': 'Farewell Ceremony 2026',
        'caption': 'Celebrating our graduating engineering training batch',
        'image_url': '/static/images/maurya_event_8.webp',
        'display_order': 4,
    },
    {
        'title': 'Annual Celebration',
        'caption': 'Students & mentors at Maurya Technical Annual Celebration',
        'image_url': '/static/images/maurya_event_10.webp',
        'display_order': 5,
    },
]


def seed_hero_highlight_photos(apps, schema_editor):
    HeroHighlightPhoto = apps.get_model('core', 'HeroHighlightPhoto')
    for item in SEED_PHOTOS:
        HeroHighlightPhoto.objects.get_or_create(
            title=item['title'],
            defaults={
                'caption': item['caption'],
                'image_url': item['image_url'],
                'display_order': item['display_order'],
                'is_active': True,
            },
        )


def unseed_hero_highlight_photos(apps, schema_editor):
    HeroHighlightPhoto = apps.get_model('core', 'HeroHighlightPhoto')
    titles = [item['title'] for item in SEED_PHOTOS]
    HeroHighlightPhoto.objects.filter(title__in=titles).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0026_herohighlightphoto'),
    ]

    operations = [
        migrations.RunPython(seed_hero_highlight_photos, unseed_hero_highlight_photos),
    ]
