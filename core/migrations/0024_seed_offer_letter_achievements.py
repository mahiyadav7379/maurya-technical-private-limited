from datetime import date
from django.db import migrations


def seed_offer_letter_achievements(apps, schema_editor):
    OfferLetterAchievement = apps.get_model('core', 'OfferLetterAchievement')
    if OfferLetterAchievement.objects.exists():
        return

    seeds = [
        {
            'student_name': 'Annu Singh',
            'company_name': 'NIVRAJ Software Solutions (P) Ltd.',
            'designation': 'Software Developer',
            'badge_text': 'OFFER LETTER RECEIVED',
            'package': '5.8 LPA',
            'course_taken': 'Python with Django Full Stack',
            'organization': 'Maurya Technical Private Limited',
            'offer_date': date(2026, 2, 15),
            'achievement_note': 'Selected as Software Developer with official corporate offer letter.',
            'image_url': '/static/images/placement_annu_singh.webp',
            'display_order': 1,
            'show_on_home': True,
            'is_active': True,
        },
        {
            'student_name': 'Kanti Pal',
            'company_name': 'Vartax Global Technologies Pvt. Ltd.',
            'designation': 'Software Engineer',
            'badge_text': 'OFFER LETTER RECEIVED',
            'package': '6.2 LPA',
            'course_taken': 'Python Full Stack & Django',
            'organization': 'Maurya Technical Private Limited',
            'offer_date': date(2026, 2, 20),
            'achievement_note': 'Received official Software Engineer offer letter from Vartax Global Technologies.',
            'image_url': '/static/images/placement_kanti_pal.webp',
            'display_order': 2,
            'show_on_home': True,
            'is_active': True,
        },
        {
            'student_name': 'Saloni Katara',
            'company_name': 'Vartax Global Technologies Pvt. Ltd.',
            'designation': 'Web Developer',
            'badge_text': 'OFFER LETTER RECEIVED',
            'package': '5.5 LPA',
            'course_taken': 'Python Web Design & Full Stack',
            'organization': 'Maurya Technical Private Limited',
            'offer_date': date(2026, 3, 5),
            'achievement_note': 'Awarded official Web Developer offer letter during campus recruitment drive.',
            'image_url': '/static/images/placement_saloni_katara.webp',
            'display_order': 3,
            'show_on_home': True,
            'is_active': True,
        },
    ]
    for item in seeds:
        OfferLetterAchievement.objects.create(**item)


def unseed_offer_letter_achievements(apps, schema_editor):
    OfferLetterAchievement = apps.get_model('core', 'OfferLetterAchievement')
    OfferLetterAchievement.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0023_offerletterachievement'),
    ]

    operations = [
        migrations.RunPython(
            seed_offer_letter_achievements,
            reverse_code=unseed_offer_letter_achievements,
        ),
    ]
