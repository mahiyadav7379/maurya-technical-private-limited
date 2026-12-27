from django.db import migrations


def seed_default_director(apps, schema_editor):
    Director = apps.get_model('core', 'Director')
    if not Director.objects.exists():
        Director.objects.create(
            section_badge="LEADERSHIP & FOUNDER'S DESK",
            section_heading='Meet Our Founder & Director',
            name='Vivek Kushawaha',
            role_badge='Founder & Director',
            organization='Maurya Technical Pvt. Ltd.',
            short_qualification='Diploma, B.Tech, M.Tech, Ph.D (pursuing)',
            role_highlights=(
                "Founder & Director\n"
                "Diploma, B.Tech, M.Tech, Ph.D (pursuing)\n"
                "Assistant Professor\n"
                "Dean Student Welfare & HOD (EE)\n"
                "MGIMT Lucknow (AKTU)"
            ),
            vision_quote=(
                "Our mission at Maurya Technical Private Limited is transforming technical graduates "
                "into enterprise-ready software engineers through practical live projects, advanced "
                "curriculum in Python, Django, AI & CAD, and direct industry mentorship."
            ),
            quote_attribution='Founder & Director',
            strategic_pillars=(
                "AKTU Academic Affiliation | Dean Student Welfare & HOD at MGIMT Lucknow\n"
                "Live Industrial Training | Hands-on practical training on real-time software\n"
                "5000+ Students Mentored | B.Tech, Diploma, BCA, MCA & M.Tech candidates\n"
                "Assured Placement Support | 500+ active recruitment partners across India"
            ),
            linkedin_url='https://www.linkedin.com/in/vivek-kushawaha-696609234?utm_source=share_via&utm_content=profile&utm_medium=member_android',
            instagram_url='https://www.instagram.com/maurya_technical_pvt_ltd?utm_source=qr&stkn=dnV6ODdmM3MwN2pj',
            whatsapp_number='918887839689',
            whatsapp_message='Hello Director Sir / Maurya Technical, I want to know about industrial training',
            image_url='/static/images/director_vivek_kushawaha.webp',
            display_order=1,
            show_on_home=True,
            is_active=True,
        )


def unseed_default_director(apps, schema_editor):
    Director = apps.get_model('core', 'Director')
    Director.objects.filter(name='Vivek Kushawaha').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0019_director'),
    ]

    operations = [
        migrations.RunPython(seed_default_director, reverse_code=unseed_default_director),
    ]
