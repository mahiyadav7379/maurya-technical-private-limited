from django.db import migrations


def seed_photos_and_leadership(apps, schema_editor):
    AdditionalDirector = apps.get_model('core', 'AdditionalDirector')
    HRHead = apps.get_model('core', 'HRHead')
    GalleryAlbum = apps.get_model('core', 'GalleryAlbum')
    GalleryPhoto = apps.get_model('core', 'GalleryPhoto')
    CampusPhoto = apps.get_model('core', 'CampusPhoto')
    JobFairPhoto = apps.get_model('core', 'JobFairPhoto')
    DevelopedProject = apps.get_model('core', 'DevelopedProject')
    Placement = apps.get_model('core', 'Placement')

    if not AdditionalDirector.objects.exists():
        AdditionalDirector.objects.create(
            section_badge="LEADERSHIP & ADDITIONAL DIRECTOR'S DESK",
            section_heading='Meet Our Additional Director',
            name='Mr. Deepak Maurya',
            role_badge='Additional Director',
            organization='Maurya Technical Pvt. Ltd.',
            short_qualification='Diploma, B.Tech – (EE)',
            qualification='Diploma, B.Tech – (EE)',
            short_designation_or_exp='Assistant Engineer',
            designation_or_exp='Assistant Engineer',
            role_highlights=(
                "Additional Director • Maurya Technical Pvt. Ltd.\n"
                "Assistant Engineer\n"
                "Electrical Engineering (EE)\n"
                "Technical Mentor"
            ),
            vision_quote=(
                "Technical education reaches its true potential when academic concepts are combined with "
                "rigorous engineering discipline and real-world project execution. At Maurya Technical, "
                "we prepare students to excel as innovative problem solvers in core engineering and modern tech domains."
            ),
            quote_attribution='Additional Director & Assistant Engineer',
            whatsapp_number='918887839689',
            whatsapp_message='Hello Mr. Deepak Maurya / Maurya Technical, I want to know about industrial training',
            call_number='+918887839689',
            image_url='/static/images/additional_director_deepak_maurya.webp',
            display_order=1,
            show_on_home=True,
            is_active=True,
        )

    if not HRHead.objects.exists():
        HRHead.objects.create(
            section_badge='TALENT ACQUISITION & HR DESK',
            section_heading='Meet Our HR Head',
            name='Mrs. Kirti Kushwaha',
            role_badge='HR Head',
            organization='Maurya Technical Pvt. Ltd.',
            short_qualification='B.Com, PGDCA, MBA',
            qualification='B.Com, PGDCA, MBA',
            short_designation_or_exp='10 Yrs Exp.',
            designation_or_exp='10 Years Corporate Experience',
            role_highlights=(
                "Company HR Head\n"
                "Talent Acquisition Lead\n"
                "Campus Placement Coordinator\n"
                "Corporate Relations"
            ),
            vision_quote=(
                "At Maurya Technical Private Limited, our HR department is dedicated to guiding students "
                "through corporate technical recruitment, coordinating mega Job Fair drives, and ensuring "
                "career transitions into top IT enterprises."
            ),
            quote_attribution='HR Head & Campus Placement Coordinator',
            whatsapp_number='918858298247',
            whatsapp_message='Hello HR Desk / Maurya Technical, I want to connect with Mrs. Kirti Kushwaha',
            call_number='8858298247',
            image_url='/static/images/hr_head_kirti_kushwaha.webp',
            display_order=1,
            show_on_home=True,
            is_active=True,
        )

    if not GalleryAlbum.objects.exists():
        year_albums = [
            {
                'title': '2026 GALLERY',
                'slug': '2026-gallery',
                'album_type': 'year_album',
                'subtitle': 'JOB FAIR & CAMPUS CEREMONIES',
                'banner_color': '#0284c7',
                'target_collection_slug': 'mou-with-college',
                'cover_image_url': '/static/images/job_fair_inauguration.webp',
                'display_order': 1,
            },
            {
                'title': '2025 GALLERY',
                'slug': '2025-gallery',
                'album_type': 'year_album',
                'subtitle': 'EXCELLENCE & FAREWELL AWARDS',
                'banner_color': '#ff5722',
                'target_collection_slug': 'farewell',
                'cover_image_url': '/static/images/maurya_event_3.webp',
                'display_order': 2,
            },
            {
                'title': '2024 GALLERY',
                'slug': '2024-gallery',
                'album_type': 'year_album',
                'subtitle': 'INDUSTRIAL TRAINING BATCH',
                'banner_color': '#8B0000',
                'target_collection_slug': 'moments',
                'cover_image_url': '/static/images/maurya_event_8.webp',
                'display_order': 3,
            },
            {
                'title': '2023 GALLERY',
                'slug': '2023-gallery',
                'album_type': 'year_album',
                'subtitle': 'ANNUAL STAGE CELEBRATION',
                'banner_color': '#7A0C0C',
                'target_collection_slug': 'farewell',
                'cover_image_url': '/static/images/maurya_event_10.webp',
                'display_order': 4,
            },
            {
                'title': '2022 GALLERY',
                'slug': '2022-gallery',
                'album_type': 'year_album',
                'subtitle': 'ALAMBAGH BATCH FELICITATION',
                'banner_color': '#1E3F66',
                'target_collection_slug': 'moments',
                'cover_image_url': '/static/images/maurya_event_13.webp',
                'display_order': 5,
            },
        ]
        for ya in year_albums:
            GalleryAlbum.objects.create(**ya)

        farewell_album = GalleryAlbum.objects.create(
            title='Farewell',
            slug='farewell',
            album_type='collection',
            subtitle='FAREWELL & AWARD CEREMONIES',
            banner_color='#ff5722',
            cover_image_url='/static/images/maurya_event_3.webp',
            display_order=10,
        )
        mou_album = GalleryAlbum.objects.create(
            title='MOU with College',
            slug='mou-with-college',
            album_type='collection',
            subtitle='COLLEGE TIE-UPS & DELEGATE WELCOMES',
            banner_color='#1E3F66',
            cover_image_url='/static/images/maurya_event_16.webp',
            display_order=11,
        )
        moments_album = GalleryAlbum.objects.create(
            title='Moments',
            slug='moments',
            album_type='collection',
            subtitle='CAMPUS & CELEBRATION MOMENTS',
            banner_color='#7A0C0C',
            cover_image_url='/static/images/maurya_event_10.webp',
            display_order=12,
        )

        photos_seed = [
            # Farewell
            (farewell_album, 'FAREWELL', 'Appreciation Certificate', 'BEST MENTORS AWARD', '/static/images/maurya_event_3.webp', True, 'bg-danger', 1),
            (farewell_album, 'FAREWELL', 'Director Award Presentation', 'EXCELLENT SERVICE AWARD', '/static/images/maurya_event_4.webp', True, 'bg-primary', 2),
            (farewell_album, 'FAREWELL', 'Apprenticeship Award', 'BEST PROJECT OF THE YEAR', '/static/images/maurya_event_5.webp', True, 'bg-success', 3),
            (farewell_album, 'FAREWELL', 'Mentor Excellence Honor', 'MENTOR EXCELLENCE HONOR', '/static/images/maurya_event_7.webp', True, 'bg-warning text-dark', 4),
            (farewell_album, 'FAREWELL', 'Farewell Ceremony 2026', 'INDUSTRIAL TRAINING BATCH', '/static/images/maurya_event_8.webp', True, 'bg-dark', 5),
            (farewell_album, 'FAREWELL', 'Outstanding Trainee Award', 'OUTSTANDING TRAINEE AWARD', '/static/images/maurya_event_9.webp', False, 'bg-danger', 6),
            (farewell_album, 'FAREWELL', 'Trophy & Honor Award', 'TROPHY PRESENTATION', '/static/images/maurya_event_1.webp', True, 'bg-danger', 7),
            (farewell_album, 'FAREWELL', 'Industrial Certification', 'INDUSTRIAL CERTIFICATION', '/static/images/maurya_event_20.webp', False, 'bg-danger', 8),
            # MOU with College
            (mou_album, 'MOU WITH COLLEGE', 'Floral Welcome & MOU', 'TRADITIONAL FLORAL WELCOME & MOU CEREMONY', '/static/images/maurya_event_16.webp', False, 'bg-primary', 1),
            (mou_album, 'MOU WITH COLLEGE', 'College Tie-Up Trophy', 'COLLEGE TIE-UP & MERIT TROPHY', '/static/images/maurya_event_18.webp', False, 'bg-primary', 2),
            (mou_album, 'MOU WITH COLLEGE', 'Collaboration Inauguration', 'CAMPUS COLLABORATION INAUGURATION', '/static/images/job_fair_inauguration.webp', False, 'bg-primary', 3),
            (mou_album, 'MOU WITH COLLEGE', 'College Delegates Welcome', 'COLLEGE DELEGATES WELCOME', '/static/images/job_fair_guest_welcome.webp', False, 'bg-primary', 4),
            (mou_album, 'MOU WITH COLLEGE', 'Faculty & Trainees Outing', 'INSTITUTE PARTNERSHIP MEET', '/static/images/maurya_event_2.webp', True, 'bg-warning text-dark', 5),
            (mou_album, 'MOU WITH COLLEGE', 'Excellence Honor Trophy', 'ACADEMIC EXCELLENCE CEREMONY', '/static/images/maurya_event_6.webp', True, 'bg-danger', 6),
            # Moments
            (moments_album, 'MOMENTS', 'Annual Stage Celebration', 'ANNUAL STAGE CELEBRATION', '/static/images/maurya_event_10.webp', False, 'bg-danger', 1),
            (moments_album, 'MOMENTS', 'Trophy & Honor Moments', 'TROPHY & HONOR MOMENTS', '/static/images/maurya_event_11.webp', False, 'bg-danger', 2),
            (moments_album, 'MOMENTS', 'Web & CAD Project Showcase', 'WEB & CAD PROJECT SHOWCASE', '/static/images/maurya_event_14.webp', False, 'bg-danger', 3),
            (moments_album, 'MOMENTS', 'Trainee Felicitation Moment', 'TRAINEE FELICITATION MOMENT', '/static/images/maurya_event_15.webp', False, 'bg-danger', 4),
            (moments_album, 'MOMENTS', 'Team & Trainee Interaction', 'TEAM & TRAINEE INTERACTION', '/static/images/campus_team_meeting.webp', False, 'bg-danger', 5),
            (moments_album, 'MOMENTS', 'Special Convention Moments', 'SPECIAL CONVENTION MOMENTS', '/static/images/job_fair_conference_hall.webp', False, 'bg-danger', 6),
        ]
        for album, tag, title, caption, img_url, show_home, badge_clr, order in photos_seed:
            GalleryPhoto.objects.create(
                album=album,
                tag=tag,
                title=title,
                caption=caption,
                image_url=img_url,
                show_in_home_celebrations=show_home,
                celebration_badge_color=badge_clr,
                display_order=order,
                is_active=True,
            )

    if not CampusPhoto.objects.exists():
        campus_seed = [
            ('Discussion & Work Area', 'Team & Trainee Discussion Area - Maurya Technical', 'fas fa-users', 'home_marquee', '/static/images/campus_team_meeting.webp', 1),
            ('High-Tech Practical Lab', 'High-Tech Practical Computer Lab & Workstations - Maurya Technical', 'fas fa-desktop', 'home_marquee', '/static/images/campus_computer_lab.webp', 2),
            ('Conference & Seminar Hall', 'Conference & Seminar Presentation Hall - Maurya Technical', 'fas fa-chalkboard-teacher', 'home_marquee', '/static/images/campus_conference_room.webp', 3),
            ("Director's Executive Cabin", 'Director Executive Cabin & Admin Office - Maurya Technical', 'fas fa-user-tie', 'home_marquee', '/static/images/campus_director_office.webp', 4),
            ('Maurya Technical Private Limited Campus', 'Alambagh Lucknow • Executive Office, Conference Rooms & High-Tech Labs', 'fas fa-building', 'about_showcase', '/static/images/maurya_building_office.webp', 5),
        ]
        for title, caption, icon, loc, img_url, order in campus_seed:
            CampusPhoto.objects.create(
                title=title,
                caption=caption,
                badge_icon=icon,
                location_section=loc,
                image_url=img_url,
                display_order=order,
                is_active=True,
            )

    if not JobFairPhoto.objects.exists():
        job_fair_seed = [
            (
                'Corporate HR Screening & Technical Interview Desk',
                'Company HR Kirti Kushwaha and senior technical interviewer panel screening aspiring candidates with the official Maurya Technical Job Fair recruitment rollout. Candidates undergo face-to-face technical assessments and resume evaluations.',
                'HR Desk • Kirti Kushwaha', 'bg-danger', 'fas fa-user-tie',
                'Havells & Airtel Recruiters', 'bg-dark', 'fas fa-handshake text-warning',
                '/static/images/job_fair_desk.webp', 1
            ),
            (
                'Chief Guest & Corporate HR Reception',
                'Founder & Director Vivek Kushawaha presenting floral bouquet to distinguished corporate guests, industry directors, and visiting HR delegates at Maurya Technical Private Limited, Alambagh Lucknow.',
                'Dignitary Welcome', 'bg-warning text-dark', 'fas fa-award',
                "Director's Reception", 'bg-success', 'fas fa-user-shield',
                '/static/images/job_fair_guest_welcome.webp', 2
            ),
            (
                'Pre-Placement Presentation & Candidate Orientation',
                'Packed executive conference hall with engineering and diploma trainees attending the pre-interview briefing, company job role descriptions, eligibility criteria, and interview process orientation.',
                'Pre-Placement Talk', 'bg-primary', 'fas fa-chalkboard-teacher',
                '500+ Trainees Attended', 'bg-dark', 'fas fa-users text-info',
                '/static/images/job_fair_conference_hall.webp', 3
            ),
            (
                'Grand Inauguration & Saraswati Puja Ceremony',
                'Traditional lamp lighting and Saraswati Vandana performed by company directors, distinguished professors, and corporate executives to formally inaugurate the Job Fair and Foundation Day celebrations.',
                'Auspicious Inauguration', 'bg-success', 'fas fa-om',
                'Saraswati Puja Ceremony', 'bg-dark', 'fas fa-sun text-warning',
                '/static/images/job_fair_inauguration.webp', 4
            ),
        ]
        for title, desc, tb, tbc, tbi, bb, bbc, bbi, img_url, order in job_fair_seed:
            JobFairPhoto.objects.create(
                title=title,
                description=desc,
                top_badge=tb,
                top_badge_class=tbc,
                top_badge_icon=tbi,
                bottom_badge=bb,
                bottom_badge_class=bbc,
                bottom_badge_icon=bbi,
                image_url=img_url,
                display_order=order,
                is_active=True,
            )

    if not DevelopedProject.objects.exists():
        projects_seed = [
            (
                'Hospital & Healthcare Management ERP System',
                'Healthcare Management ERP',
                'Healthcare',
                'bg-danger',
                'fas fa-heartbeat',
                'Live Production',
                'OPD/IPD patient records, pathology labs & automated billing engine.',
                'A full-fledged medical enterprise solution handling OPD/IPD patient registration, electronic health records (EHR), pathology test workflows, doctor appointments, and integrated pharmacy billing.',
                "Real-time bed allocation and doctor schedule management\nAutomated prescription generation & pathology report tracking\nGST-compliant medical billing & insurance claim processing",
                'Python, Django, PostgreSQL',
                '/static/images/project_1_healthcare_erp.webp',
                1,
            ),
            (
                'Next-Gen Multi-Vendor E-Commerce Platform',
                'Multi-Vendor Marketplace',
                'E-Commerce',
                'bg-primary',
                'fas fa-shopping-cart',
                'Razorpay Ready',
                'Inventory management, payment gateway & live order shipment tracking.',
                'Modern high-volume e-commerce marketplace featuring multi-seller inventory management, real-time order tracking, automated customer invoices, and secured payment gateway integrations.',
                "Razorpay & UPI online payment integration with instant webhooks\nAdvanced product filtering, wishlist & customer review system\nVendor analytics dashboard with sales revenue visual charts",
                'React, Django REST, Redis',
                '/static/images/project_2_ecommerce_platform.webp',
                2,
            ),
            (
                'AI-Powered Examination & Assessment Portal',
                'AI Online Exam Portal',
                'AI & EdTech',
                'bg-dark',
                'fas fa-brain',
                'AI Proctoring',
                'Face recognition proctoring, timer auto-submit & QR certificate verification.',
                'Intelligent EdTech assessment engine built with Python and AI computer vision. Features live webcam proctoring, face mismatch detection, tab-switch monitoring, and automated scorecard generation.',
                "Real-time AI face verification & multiple-person detection\nRandomized question bank with countdown timers and auto-submit\nInstant verified certification with unique verifiable QR codes",
                'Python AI, OpenCV, WebSockets',
                '/static/images/project_3_ai_exam_portal.webp',
                3,
            ),
            (
                'Corporate HRMS & Payroll Automation System',
                'Corporate HRMS & Payroll',
                'Enterprise HR',
                'bg-warning text-dark',
                'fas fa-user-check',
                'Deployed',
                'Biometric attendance sync, leave hierarchies & PDF salary slips generation.',
                'Enterprise human resource management software streamlining biometric attendance sync, automated leave approval hierarchies, statutory PF/ESI calculations, and one-click salary slip generation.',
                "Employee self-service portal with PDF salary slip downloads\nMulti-level manager approval workflow for leave & reimbursement\nBiometric device API sync for real-time check-in/check-out",
                'Django, Chart.js, PDFKit',
                '/static/images/project_4_hrms_payroll.webp',
                4,
            ),
        ]
        for title, home_title, cat, cat_cls, cat_icon, status, short_sum, full_desc, feats, tech, img_url, order in projects_seed:
            DevelopedProject.objects.create(
                title=title,
                home_card_title=home_title,
                category_badge=cat,
                category_badge_class=cat_cls,
                category_icon=cat_icon,
                status_badge=status,
                short_summary=short_sum,
                full_description=full_desc,
                key_features=feats,
                tech_stack=tech,
                image_url=img_url,
                show_on_home=True,
                display_order=order,
                is_active=True,
            )

    # Set clean ordering on existing Placement rows
    home_placement_order = {'Annu Singh': 1, 'Kanti Pal': 2, 'Saloni Katara': 3}
    for idx, p in enumerate(Placement.objects.all().order_by('id'), start=4):
        if p.student_name in home_placement_order:
            p.display_order = home_placement_order[p.student_name]
            p.show_on_home = True
        else:
            p.display_order = idx
            p.show_on_home = False
        p.save(update_fields=['display_order', 'show_on_home'])


def unseed_photos_and_leadership(apps, schema_editor):
    for model_name in (
        'AdditionalDirector', 'HRHead', 'GalleryPhoto', 'GalleryAlbum',
        'CampusPhoto', 'JobFairPhoto', 'DevelopedProject'
    ):
        apps.get_model('core', model_name).objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0021_additionaldirector_campusphoto_developedproject_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_photos_and_leadership, reverse_code=unseed_photos_and_leadership),
    ]
