from django.db import migrations


def seed_default_md(apps, schema_editor):
    ManagingDirector = apps.get_model('core', 'ManagingDirector')
    if not ManagingDirector.objects.exists():
        ManagingDirector.objects.create(
            section_badge='EXECUTIVE LEADERSHIP & MD DESK',
            section_heading='Meet Our Managing Director',
            name='Mrs. Rupam Maurya',
            role_badge='Managing Director (MD)',
            organization='Maurya Technical Pvt. Ltd.',
            role_highlights=(
                "Managing Director (MD) • Maurya Technical Pvt. Ltd.\n"
                "Corporate Operations Lead\n"
                "Strategic Management\n"
                "MBA Professional"
            ),
            short_qualification='MBA',
            qualification='Master of Business Administration (MBA)',
            short_experience='7 Years Experience',
            experience='07 Years Industry Experience',
            vision_quote=(
                "Our core vision at Maurya Technical Private Limited is creating world-class opportunities "
                "for technical aspirants through structured industrial programs, strong corporate alignments, "
                "and strategic academic leadership. We are committed to building India's finest technical workforce."
            ),
            quote_attribution='Managing Director (MD) • MBA',
            whatsapp_number='918887839689',
            whatsapp_message=(
                'Hello Mrs. Rupam Maurya / Maurya Technical, I want to know about '
                'industrial training and corporate programs'
            ),
            call_number='+918887839689',
            image_url='/static/images/md_rupam_maurya.webp',
            display_order=1,
            show_on_home=True,
            is_active=True,
        )


def unseed_default_md(apps, schema_editor):
    ManagingDirector = apps.get_model('core', 'ManagingDirector')
    ManagingDirector.objects.filter(name='Mrs. Rupam Maurya').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0016_managingdirector_alter_faculty_photo'),
    ]

    operations = [
        migrations.RunPython(seed_default_md, reverse_code=unseed_default_md),
    ]
