import os
import re
import uuid
import logging
from datetime import date, timedelta
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.core.files.base import ContentFile
from django.db import transaction
from django.http import JsonResponse, FileResponse, Http404, HttpResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db.models import Q, Count, Sum
from django.db.models.functions import Coalesce
from django.core.mail import send_mail
from django.conf import settings
import random
import json
from .notes_data import COURSES_DATA, BRANCHES_DATA, YEAR_SEMESTER_MAP, SUBJECTS_DB, get_subjects_for_selection
from .trainings_data import (
    PROGRAMS_DATA,
    BRANCHES_DATA as TRAINING_BRANCHES_DATA,
    TECHNOLOGIES_DATA
)
from .models import (
    TrainingCourse, Placement, OfferLetterAchievement, TeamMember, Director, ManagingDirector,
    AdditionalDirector, HRHead, GalleryAlbum, GalleryPhoto, CampusPhoto,
    HeroHighlightPhoto, JobFairPhoto, DevelopedProject, Branch,
    Certificate, Registration, ContactMessage, BlogPost,
    Faculty, FacultyAttendance, StudentAttendance, SalarySlip, PopUpLead,
    BreakingNews, EngineeringNote, TempUploadedPhoto, PendingRegistration,
    PasswordResetOTP, StoredMediaFile,
    TestCategory, TestSubject, Test, Question, AnswerOption, StudentProfile, TestAttempt, StudentAnswer, TestResult, SkillTestCertificate
)
from .forms import RegistrationForm, StudentProfileForm, ContactForm, CertificateSearchForm
from .utils import (
    verify_recaptcha, is_recaptcha_test_mode, validate_indian_phone,
    validate_strict_email, validate_uploaded_image, generate_otp,
    check_rate_limit, get_client_ip, is_email_provider_configured,
    send_email_otp, is_sms_gateway_configured, send_sms_otp
)

security_logger = logging.getLogger('core.security')


def serve_media(request, path):
    """
    Serve uploaded media files in both DEBUG=True and DEBUG=False environments.
    Checks local MEDIA_ROOT first, then repository media/ directory, then
    persistent StoredMediaFile rows in the database.
    """
    import mimetypes
    from django.core.exceptions import SuspiciousFileOperation
    from django.utils._os import safe_join

    clean_path = (path or '').replace('\\', '/').lstrip('/')
    if not clean_path or clean_path.startswith('temp_uploads/') or '..' in clean_path.split('/'):
        raise Http404("Media file not found")

    content_type = mimetypes.guess_type(clean_path)[0] or 'application/octet-stream'

    candidate_roots = [str(settings.MEDIA_ROOT)]
    repo_media_root = str(settings.BASE_DIR / 'media')
    if repo_media_root not in candidate_roots:
        candidate_roots.append(repo_media_root)

    for root in candidate_roots:
        try:
            full_path = safe_join(root, clean_path)
        except SuspiciousFileOperation:
            raise Http404("Invalid media path")
        if os.path.isfile(full_path):
            response = FileResponse(open(full_path, 'rb'), content_type=content_type)
            response['Cache-Control'] = 'public, max-age=2592000'
            response['X-Content-Type-Options'] = 'nosniff'
            return response

    try:
        stored = StoredMediaFile.objects.filter(name=clean_path).first()
    except Exception:
        stored = None

    if stored:
        resp_type = stored.content_type or content_type
        response = HttpResponse(bytes(stored.data), content_type=resp_type)
        response['Cache-Control'] = 'public, max-age=2592000'
        response['X-Content-Type-Options'] = 'nosniff'
        return response

    raise Http404("Media file not found")


def home(request):
    courses = TrainingCourse.objects.filter(is_active=True)[:8]
    placements = Placement.objects.all().order_by('-placed_year', '-created_at')[:10]
    home_placements = list(
        Placement.objects.filter(show_on_home=True).order_by('display_order', '-placed_year', '-created_at')
    )
    placement_marquee_items = []
    if home_placements:
        while len(placement_marquee_items) < 6:
            placement_marquee_items.extend(home_placements)
    offer_letter_achievements = list(
        OfferLetterAchievement.objects.filter(is_active=True, show_on_home=True)
        .order_by('display_order', '-created_at', 'id')
    )
    offer_letter_marquee_items = []
    if offer_letter_achievements:
        while len(offer_letter_marquee_items) < 6:
            offer_letter_marquee_items.extend(offer_letter_achievements)
    team_members = list(
        TeamMember.objects.filter(is_active=True, show_on_home=True).order_by('display_order', 'id')
    )
    team_marquee_items = []
    if team_members:
        # Ensure Set 1 is wide enough (>= 6 cards) so the -50% CSS marquee loops seamlessly
        while len(team_marquee_items) < 6:
            team_marquee_items.extend(team_members)
    campus_photos = list(
        CampusPhoto.objects.filter(is_active=True, location_section__in=['home_marquee', 'both']).order_by('display_order', 'id')
    )
    hero_student_photos = list(
        HeroHighlightPhoto.objects.filter(is_active=True).order_by('display_order', 'id')
    )
    celebration_photos = list(
        GalleryPhoto.objects.filter(is_active=True, show_in_home_celebrations=True).order_by('display_order', 'id')
    )
    developed_projects = list(
        DevelopedProject.objects.filter(is_active=True, show_on_home=True).order_by('display_order', 'id')
    )
    branches = Branch.objects.all()
    latest_blogs = BlogPost.objects.all().order_by('-created_at')[:3]
    has_director_records = Director.objects.exists()
    director = (
        Director.objects.filter(is_active=True, show_on_home=True)
        .order_by('display_order', 'id')
        .first()
    )
    has_additional_director_records = AdditionalDirector.objects.exists()
    additional_director = (
        AdditionalDirector.objects.filter(is_active=True, show_on_home=True)
        .order_by('display_order', 'id')
        .first()
    )
    has_md_records = ManagingDirector.objects.exists()
    managing_director = (
        ManagingDirector.objects.filter(is_active=True, show_on_home=True)
        .order_by('display_order', 'id')
        .first()
    )
    has_hr_head_records = HRHead.objects.exists()
    hr_head = (
        HRHead.objects.filter(is_active=True, show_on_home=True)
        .order_by('display_order', 'id')
        .first()
    )
    home_skill_tests = list(
        Test.objects.filter(
            is_published=True,
            is_active=True,
            show_on_home=True,
            category__is_active=True,
        )
        .select_related('category')
        .prefetch_related('subjects')
        .annotate(
            annotated_total_questions=Count('questions', filter=Q(questions__is_active=True)),
            annotated_total_marks=Coalesce(
                Sum('questions__marks', filter=Q(questions__is_active=True)),
                Decimal('0.00'),
            ),
        )
        .order_by('display_order', '-created_at')
    )

    context = {
        'courses': courses,
        'placements': placements,
        'placement_marquee_items': placement_marquee_items,
        'offer_letter_achievements': offer_letter_achievements,
        'offer_letter_marquee_items': offer_letter_marquee_items,
        'team_members': team_members,
        'team_marquee_items': team_marquee_items,
        'campus_photos': campus_photos,
        'hero_student_photos': hero_student_photos,
        'celebration_photos': celebration_photos,
        'developed_projects': developed_projects,
        'branches': branches,
        'latest_blogs': latest_blogs,
        'director': director,
        'has_director_records': has_director_records,
        'additional_director': additional_director,
        'has_additional_director_records': has_additional_director_records,
        'managing_director': managing_director,
        'has_md_records': has_md_records,
        'hr_head': hr_head,
        'has_hr_head_records': has_hr_head_records,
        'home_skill_tests': home_skill_tests,
    }
    return render(request, 'home.html', context)


def about(request):
    team_members = TeamMember.objects.filter(is_active=True).order_by('display_order', 'id')
    campus_showcase = (
        CampusPhoto.objects.filter(is_active=True, location_section__in=['about_showcase', 'both'])
        .order_by('display_order', 'id')
        .first()
    )
    return render(request, 'about.html', {
        'team_members': team_members,
        'campus_showcase': campus_showcase,
    })



def trainings(request, program=None, branch=None):
    q = request.GET.get('q', '').strip()

    # 1. Resolve selected program (support legacy slugs for backward compatibility)
    legacy_program_map = {
        'summer-training': '6-month-summer-training',
        'summer_training': '6-month-summer-training',
        'summer-internship': 'internship',
        'builder-training': 'internship',
        '6-month-internship': 'internship',
        'winter-internship': '6-month-winter-training',
        'winter_training': '6-month-winter-training',
        '6-month-apprenticeship': 'apprenticeship',
    }
    raw_program = (program or request.GET.get('program', '')).lower().strip()
    selected_program = legacy_program_map.get(raw_program, raw_program)
    if selected_program and selected_program not in PROGRAMS_DATA:
        selected_program = ''

    # 2. Resolve selected branch
    selected_branch = (branch or request.GET.get('branch', '')).lower().strip()
    if selected_branch and selected_branch not in TRAINING_BRANCHES_DATA:
        selected_branch = ''

    # 3. Resolve selected technology
    selected_tech = request.GET.get('tech', '').lower().strip()

    has_program = bool(selected_program)
    has_branch = bool(selected_branch)
    has_selection = bool(has_program and has_branch)

    # Active technologies for current branch
    current_technologies = []
    if selected_branch in TECHNOLOGIES_DATA:
        current_technologies = TECHNOLOGIES_DATA[selected_branch]
        if q:
            current_technologies = [
                t for t in current_technologies
                if q.lower() in t['title'].lower()
                or q.lower() in t['hindi_title'].lower()
                or q.lower() in t['short_desc'].lower()
                or any(q.lower() in tool.lower() for tool in t['tools'])
            ]

    # Database courses for backward compatibility
    courses = TrainingCourse.objects.filter(is_active=True)
    if q and not current_technologies:
        courses = courses.filter(
            Q(title__icontains=q) | Q(short_description__icontains=q) | Q(category__icontains=q)
        )

    context = {
        'programs_data': PROGRAMS_DATA,
        'branches_data': TRAINING_BRANCHES_DATA,
        'technologies_data': TECHNOLOGIES_DATA,
        'programs_json': json.dumps(PROGRAMS_DATA),
        'branches_json': json.dumps(TRAINING_BRANCHES_DATA),
        'technologies_json': json.dumps(TECHNOLOGIES_DATA),
        'selected_program': selected_program,
        'selected_branch': selected_branch,
        'selected_tech': selected_tech,
        'has_program': has_program,
        'has_branch': has_branch,
        'has_selection': has_selection,
        'current_technologies': current_technologies,
        'courses': courses,
        'search_query': q,
    }
    return render(request, 'trainings.html', context)


def course_detail(request, slug):
    course = TrainingCourse.objects.filter(slug=slug).first()
    if not course:
        course = TrainingCourse.objects.filter(slug__startswith=slug).first()
    if not course:
        course = get_object_or_404(TrainingCourse, slug=slug)

    related_courses = TrainingCourse.objects.filter(is_active=True).exclude(id=course.id)[:4]

    # Dynamic syllabus and tools tailored for each design domain
    curriculum_data = {
        "machine-design": {
            "modules": [
                {"num": "01", "title": "Engineering Drawing Fundamentals", "desc": "Standard projections, orthographic views, sectioning, dimensioning, and GD&T conventions."},
                {"num": "02", "title": "AutoCAD 2D Drafting & Detailing", "desc": "Commands, layers, isometric drawings, component layouts, and production drawing sheets."},
                {"num": "03", "title": "SolidWorks 3D Parametric Modeling", "desc": "Part modeling, sketch constraints, extrude, revolve, sweep, loft, and feature tree management."},
                {"num": "04", "title": "CATIA Surface & Sheet Metal Design", "desc": "Wireframe and surface workbench, generative shape design, sheet metal bends, and stamping features."},
                {"num": "05", "title": "3D Modeling & Freeform Surfacing", "desc": "Advanced hybrid modeling, complex curvature, fillets, blends, and product aesthetics."},
                {"num": "06", "title": "2D Drafting & Production Blueprints", "desc": "Bill of Materials (BOM), exploded views, tolerance stacking, and manufacturing blueprints."},
                {"num": "07", "title": "Machine Components & Assembly Modeling", "desc": "Mates, fasteners, gear trains, shafts, bearings, interference checks, and motion study."},
                {"num": "08", "title": "Mechanical Design Basics & Prototyping", "desc": "Material selection, stress concentration basics, 3D printing preparation, and capstone project."}
            ],
            "tools": ["AutoCAD Mechanical", "SolidWorks", "CATIA", "ANSYS FEA", "GD&T", "Keyshot 3D"],
            "projects": [
                {"name": "Automotive Gearbox Assembly", "desc": "Complete CAD assembly with gear ratios, shaft sizing, and casing blueprints."},
                {"name": "Hydraulic Pump & Valve Design", "desc": "Internal flow casing, impeller modeling, and sectioned fabrication drawings."}
            ]
        },
        "circuit-design": {
            "modules": [
                {"num": "01", "title": "Basic Electronics & Components", "desc": "Resistors, capacitors, diodes, transistors, op-amps, and active/passive circuit behavior."},
                {"num": "02", "title": "Electrical Circuit Basics & Laws", "desc": "Ohm's law, Kirchhoff's laws, AC/DC analysis, power calculations, and filter circuits."},
                {"num": "03", "title": "PCB Design Fundamentals", "desc": "Schematic capture, footprint assignment, track routing, ground planes, and design rule checks (DRC)."},
                {"num": "04", "title": "Circuit Simulation & SPICE Analysis", "desc": "Transient analysis, frequency response, waveform verification, and tolerance testing."},
                {"num": "05", "title": "Arduino Basics & Interfacing", "desc": "Microcontroller architecture, digital/analog I/O, PWM, sensor interfacing, and serial communication."},
                {"num": "06", "title": "Embedded System Basics & Firmware", "desc": "Embedded C programming, interrupt handling, timers, ADC, and hardware abstraction."},
                {"num": "07", "title": "Proteus Virtual Lab Simulation", "desc": "Interactive circuit simulation, MCU code debugging, virtual instruments, and oscilloscope testing."},
                {"num": "08", "title": "KiCad / EasyEDA Multilayer PCB Routing", "desc": "Double-sided and multilayer routing, Gerber file generation, BOM export, and SMD assembly prep."}
            ],
            "tools": ["KiCad", "EasyEDA", "Proteus", "Arduino IDE", "Multisim", "Altium Basics"],
            "projects": [
                {"name": "Smart IoT Sensor Node PCB", "desc": "Double-sided board with power regulation, ESP32 MCU, and analog sensor conditioning."},
                {"name": "Digital Battery Management Circuit", "desc": "Overvoltage protection, thermal cut-off, and LED status indicators."}
            ]
        },
        "building-design": {
            "modules": [
                {"num": "01", "title": "Architectural Drawing & Symbols", "desc": "Standard building symbols, scales, line weights, elevation tags, and site orientation."},
                {"num": "02", "title": "AutoCAD Civil 2D Drafting", "desc": "Walls, doors, windows, hatching, dimensioning, layers, blocks, and plot sheet setup."},
                {"num": "03", "title": "2D Floor Plan & Residential Layouts", "desc": "Vastu/functional room layout planning, circulation spaces, staircase design, and toilet layouts."},
                {"num": "04", "title": "3D Building Modeling & Masses", "desc": "Converting 2D floor plans into 3D massing models, parapets, roof terraces, and balconies."},
                {"num": "05", "title": "Revit Architecture & BIM Modeling", "desc": "Parametric walls, curtain walls, floors, roofs, schedules, materials, and family creation."},
                {"num": "06", "title": "SketchUp 3D Architectural Exterior", "desc": "Push-pull modeling, component libraries, 3D terrain modeling, and daylight study."},
                {"num": "07", "title": "Building Planning & Municipal Norms", "desc": "FAR, set-backs, ground coverage, parking norms, fire safety, and municipal approval layouts."},
                {"num": "08", "title": "Structural Drawing Basics & Blueprints", "desc": "Column grid layouts, footing details, beam-slab reinforcement schedules, and capstone project."}
            ],
            "tools": ["AutoCAD Civil", "Revit Architecture", "SketchUp", "STAAD.Pro Basics", "Lumion", "Photoshop"],
            "projects": [
                {"name": "Multi-Storey Residential Apartment Plan", "desc": "Complete municipal approval drawing set with 2D plans, sections, and 3D elevation."},
                {"name": "Commercial Office Complex BIM", "desc": "3D Revit model with doors/windows schedules and realistic walkthrough animation."}
            ]
        },
        "interior-design": {
            "modules": [
                {"num": "01", "title": "Space Planning & Anthropometrics", "desc": "Ergonomics, spatial zoning, traffic clearance, human dimension standards, and bubble diagrams."},
                {"num": "02", "title": "Furniture Layout & Detailing", "desc": "Custom modular furniture planning, wardrobe internals, TV units, modular kitchens, and beds."},
                {"num": "03", "title": "AutoCAD Interior Working Drawings", "desc": "Reflected ceiling plans (RCP), electrical layout, flooring pattern drawings, and wall elevations."},
                {"num": "04", "title": "SketchUp 3D Interior Modeling", "desc": "Creating interior volumes, precision furniture modeling, custom moldings, and 3D Warehouse assets."},
                {"num": "05", "title": "3D Interior Modeling & Styling", "desc": "Soft furnishings, curtains, rugs, decorative accents, wall panels, and indoor landscaping."},
                {"num": "06", "title": "V-Ray / Rendering & Material Creation", "desc": "PBR materials, wood veneers, marble, fabrics, camera field-of-view, and photorealistic rendering."},
                {"num": "07", "title": "Material & Color Selection", "desc": "Color psychology, finishes, laminate swatches, wallpaper selection, tile patterns, and mood boards."},
                {"num": "08", "title": "Lighting Design & Walkthroughs", "desc": "Ambient, task, and accent lighting, false ceiling light coves, Lumion walkthrough animation, and portfolio."}
            ],
            "tools": ["SketchUp", "AutoCAD", "V-Ray", "Lumion", "Adobe Photoshop", "Enscape"],
            "projects": [
                {"name": "Luxury 3BHK Residence Interior", "desc": "Complete modular kitchen design, master bedroom suite, and 4K photorealistic V-Ray renders."},
                {"name": "Modern Co-Working Office Interior", "desc": "Reception lobby, open workstations, executive cabin, and acoustic ceiling plan."}
            ]
        },
        "textile-design": {
            "modules": [
                {"num": "01", "title": "Textile Designing Basics", "desc": "Fiber to fabric journey, yarn classifications, plain/twill/satin weave structures, and count systems."},
                {"num": "02", "title": "Fabric Design & Weave Structures", "desc": "Drafting, lifting plans, cross-sections, motif placement, and handloom/powerloom understanding."},
                {"num": "03", "title": "Pattern Making & Repeat Systems", "desc": "Straight repeats, half-drop, brick, diamond repeats, toss patterns, and border layouts."},
                {"num": "04", "title": "Surface Design & Ornamentation", "desc": "Tie-dye, batik, block printing, screen printing fundamentals, embroidery motifs, and texture effects."},
                {"num": "05", "title": "Digital Textile Printing (DTP)", "desc": "Color profiles, raster vs vector, sublimation, reactive digital printing, and RIP software setup."},
                {"num": "06", "title": "Photoshop for Textile Design", "desc": "Color separation, cleaning artwork, indexing, tonal prints, and floral artwork development."},
                {"num": "07", "title": "CorelDRAW Vector Fabric Patterns", "desc": "Geometric patterns, vector motifs, seamless tile generation, scale adjustment, and production colorways."},
                {"num": "08", "title": "Color & Pattern Development", "desc": "Color forecasting, seasonal palette boards, fabric swatch sampling, and commercial textile portfolio."}
            ],
            "tools": ["Adobe Photoshop", "CorelDRAW", "NedGraphics Basics", "Textile CAD", "Pantone Guides"],
            "projects": [
                {"name": "Home Furnishing Fabric Collection", "desc": "Curtain and upholstery coordinates with 4 seamless colorways and digital print specifications."},
                {"name": "Ethnic Apparel Print Capsule", "desc": "Block-print inspired floral coordinates for sarees and ethnic tunics with production repeats."}
            ]
        },
        "fashion-design": {
            "modules": [
                {"num": "01", "title": "Fashion Illustration & Croquis", "desc": "8-head and 10-head figure proportions, posture posing, facial features, and fashion rendering."},
                {"num": "02", "title": "Garment Designing & Silhouettes", "desc": "Necklines, collars, sleeves, skirts, trousers, bodice styles, and design balance principles."},
                {"num": "03", "title": "Pattern Making & Block Drafting", "desc": "Standard measurement taking, basic bodice block, skirt block, sleeve block, and dart manipulation."},
                {"num": "04", "title": "Draping Techniques on Dress Form", "desc": "Muslin preparation, basic bodice draping, cowl necks, princess seams, gathers, and pleating."},
                {"num": "05", "title": "Textile & Fabric Knowledge", "desc": "Fabric grainline, drape characteristics, knits vs wovens, lining, interfacings, and trim selection."},
                {"num": "06", "title": "CorelDRAW / Photoshop for Fashion", "desc": "Digital flat sketches (tech packs), mood board creation, fabric rendering, and spec sheets."},
                {"num": "07", "title": "Fashion CAD & Pattern Grading", "desc": "Computer-aided pattern drafting, grading across size charts (S, M, L, XL), and marker planning."},
                {"num": "08", "title": "Apparel Design & Collection Portfolio", "desc": "Theme-based 5-look capsule collection, stitching tech packs, cost calculation, and runway portfolio."}
            ],
            "tools": ["CorelDRAW", "Adobe Illustrator", "Adobe Photoshop", "Fashion CAD", "Pattern Drafting Tools"],
            "projects": [
                {"name": "Seasonal Capsule Collection", "desc": "5-look digital illustration line-up with tech packs, fabric swatches, and flat sketches."},
                {"name": "Boutique Evening Gown Construction", "desc": "Draped pattern, corset detailing, fabric estimation, and production spec sheet."}
            ]
        }
    }

    # Match slug to curriculum key
    curriculum_key = None
    for key in curriculum_data.keys():
        if key in slug:
            curriculum_key = key
            break

    if curriculum_key:
        active_data = curriculum_data[curriculum_key]
        syllabus_modules = active_data["modules"]
        tools_list = active_data["tools"]
        projects_list = active_data["projects"]
    else:
        # Default Web Design modules
        syllabus_modules = [
            {"num": "01", "title": "Web Architecture & Semantic HTML5", "desc": "Internet structure, client-server lifecycle, semantic HTML5 tags, accessible web forms, tables, modern media embedding, and SEO metadata."},
            {"num": "02", "title": "Modern Styling with CSS3, Flexbox & CSS Grid", "desc": "CSS box model, responsive layouts with Flexbox and CSS Grid, responsive typography, media queries, CSS transitions, and smooth animations."},
            {"num": "03", "title": "Responsive UI Frameworks & Bootstrap 5", "desc": "Mobile-first responsive design, Bootstrap 5 components, navbar, modals, cards, carousels, forms, and custom utility classes."},
            {"num": "04", "title": "Interactive Client-Side JavaScript & DOM", "desc": "JavaScript ES6+ fundamentals, DOM manipulation, event listeners, form validation, Fetch API / AJAX for dynamic asynchronous web experiences."},
            {"num": "05", "title": "Python Programming Essentials for Web", "desc": "Python syntax, control flow, functions, modular architecture, Object-Oriented Programming (OOP) classes, inheritance, and exception handling."},
            {"num": "06", "title": "Django Web Framework & MVT Architecture", "desc": "Django project & app architecture, Model-View-Template (MVT) pattern, URL dispatcher, Jinja-style template tags, filters, and inheritance."},
            {"num": "07", "title": "Database Modeling, ORM & User Authentication", "desc": "Django ORM models, migrations, PostgreSQL/SQLite integration, admin customization, user signup/login, sessions, and role permissions."},
            {"num": "08", "title": "REST APIs, Live Capstone Project & Deployment", "desc": "Building RESTful APIs with Django REST Framework, real-world live project development, Git & GitHub version control, and production cloud hosting."}
        ]
        tools_list = ["HTML5", "CSS3", "JavaScript", "Bootstrap 5", "Python 3", "Django 5", "PostgreSQL", "SQLite", "Git & GitHub", "VS Code", "Postman", "Figma"]
        projects_list = [
            {"name": "Dynamic E-Commerce Marketplace", "desc": "Product catalog, shopping cart, checkout, and admin order tracking."},
            {"name": "Corporate Business & Agency Portal", "desc": "Interactive services showcase, lead capture forms, and blog publishing."},
            {"name": "Student Assessment & Exam Portal", "desc": "Timed quizzes, automated grading, user dashboards, and certificate generation."},
            {"name": "Interactive Personal Portfolio Website", "desc": "Showcasing live projects, contact inquiries, and responsive resume sections."}
        ]

    context = {
        'course': course,
        'related_courses': related_courses,
        'syllabus_modules': syllabus_modules,
        'tools_list': tools_list,
        'projects_list': projects_list,
    }
    return render(request, 'course_detail.html', context)


def fees_structure(request):
    all_courses = TrainingCourse.objects.filter(is_active=True).order_by('id')
    python_course = TrainingCourse.objects.filter(slug='python-web-design').first()
    if not python_course:
        python_course = all_courses.first()

    software_web_courses = all_courses.filter(category__in=[
        'Web Design', 'Software Development', 'Full Stack Development', 
        'Data Science & AI', 'Mobile App Development'
    ])
    machine_courses = all_courses.filter(category='Machine Design')
    circuit_courses = all_courses.filter(category='Circuit Design')
    building_interior_courses = all_courses.filter(category__in=['Building Design', 'Interior Design'])
    textile_fashion_courses = all_courses.filter(category__in=['Textile Design', 'Fashion Design'])

    context = {
        'all_courses': all_courses,
        'python_course': python_course,
        'software_web_courses': software_web_courses,
        'machine_courses': machine_courses,
        'circuit_courses': circuit_courses,
        'building_interior_courses': building_interior_courses,
        'textile_fashion_courses': textile_fashion_courses,
    }
    return render(request, 'fees.html', context)


web_design_hub = fees_structure


def admission_fees(request):
    """
    Dedicated Admission & Fee Structure page for B.Tech (Rs 4,000),
    M.Tech (Rs 5,000), and MBA (Rs 5,000) Practical Industrial Training 2026.
    Supports both direct form POST and AJAX inquiries.
    """
    courses = TrainingCourse.objects.filter(is_active=True).order_by('id')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        degree = request.POST.get('degree', 'B.Tech').strip()
        branch = request.POST.get('branch', '').strip()
        college_or_city = request.POST.get('college_or_city', '').strip()
        course_interest = request.POST.get('course_interest', '').strip()

        is_ajax = (request.headers.get('x-requested-with') == 'XMLHttpRequest' or 
                   request.POST.get('is_ajax') == '1')

        if not name:
            msg = "Kripya apna poora naam (Full Name) enter karein."
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': msg}, status=400)
            messages.error(request, msg)
            return render(request, 'admission_fees.html', {'courses': courses, 'selected_degree': degree})

        is_valid_phone, phone_result = validate_indian_phone(phone)
        if not is_valid_phone:
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': phone_result}, status=400)
            messages.error(request, phone_result)
            return render(request, 'admission_fees.html', {'courses': courses, 'selected_degree': degree})

        if 'M.Tech' in degree:
            fee_amount = "₹5,000"
        elif 'MBA' in degree:
            fee_amount = "₹5,000"
        else:
            fee_amount = "₹4,000"

        stream_desc = f"Degree: {degree} (Fees: {fee_amount})"
        if branch:
            stream_desc += f" | Branch: {branch}"
        if course_interest:
            stream_desc += f" | Course: {course_interest}"

        PopUpLead.objects.create(
            name=name,
            phone=phone_result,
            email=email,
            lead_type='btech_counselling',
            branch_or_stream=stream_desc,
            college_or_city=college_or_city,
        )

        success_msg = f"Dhanyawaad {name}! Aapka {degree} (Fees: {fee_amount}) ke liye admission inquiry safaltapoorvak receive ho gaya hai. Maurya Technical Counselor aapse jald hi call ({phone_result}) par sampark karenge."

        if is_ajax:
            return JsonResponse({'status': 'success', 'message': success_msg})

        messages.success(request, success_msg)
        return redirect('admission_fees')

    selected_degree = request.GET.get('degree', 'B.Tech').strip()
    return render(request, 'admission_fees.html', {
        'courses': courses,
        'selected_degree': selected_degree,
    })


def jobs_for_freshers(request):
    """
    Dedicated Jobs for Freshers 2026 page.
    Displays curated fresher job openings across CS/IT, Mechanical, Civil/Interior,
    Electronics and Fashion/Textile with direct online application support.
    """
    fresher_jobs = [
        {
            'id': 'web-dev',
            'title': 'Junior Python / Full Stack Web Developer',
            'category': 'IT & Software',
            'eligibility': 'B.Tech (CS/IT), BCA, MCA, B.Sc (CS)',
            'passing_years': '2024, 2025, 2026',
            'experience': 'Fresher (0 - 1 Yr)',
            'package': '₹3.2 - ₹5.0 LPA',
            'location': 'Lucknow / Hybrid / Noida',
            'skills': ['Python', 'Django / Flask', 'HTML5 & CSS3', 'JavaScript', 'REST APIs', 'SQL Database'],
            'vacancies': 12,
            'badge_color': 'danger',
            'icon': 'fa-code'
        },
        {
            'id': 'cad-mech',
            'title': 'Junior CAD / Mechanical Design Engineer',
            'category': 'Mechanical CAD',
            'eligibility': 'B.Tech Mechanical / Diploma Mechanical',
            'passing_years': '2024, 2025, 2026',
            'experience': 'Fresher (0 - 1 Yr)',
            'package': '₹2.8 - ₹4.5 LPA',
            'location': 'Lucknow Industrial Area / Kanpur',
            'skills': ['AutoCAD 2D/3D', 'SolidWorks', 'CATIA', 'Engineering Drawings', 'GD&T Basics'],
            'vacancies': 8,
            'badge_color': 'danger',
            'icon': 'fa-cogs'
        },
        {
            'id': 'civil-interior',
            'title': 'Civil BIM & Interior Design Trainee',
            'category': 'Civil & Architecture',
            'eligibility': 'B.Tech Civil / Architecture / Diploma Civil',
            'passing_years': '2024, 2025, 2026',
            'experience': 'Fresher (0 - 1 Yr)',
            'package': '₹2.6 - ₹4.2 LPA',
            'location': 'Lucknow / Delhi NCR',
            'skills': ['AutoCAD Civil', 'Revit Architecture', 'SketchUp / V-Ray', '2D Plans', '3D Elevation'],
            'vacancies': 10,
            'badge_color': 'danger',
            'icon': 'fa-city'
        },
        {
            'id': 'circuit-embedded',
            'title': 'Embedded Systems & Circuit Design Trainee',
            'category': 'Electronics & Hardware',
            'eligibility': 'B.Tech / Diploma in EC, EN, Electrical',
            'passing_years': '2024, 2025, 2026',
            'experience': 'Fresher (0 - 1 Yr)',
            'package': '₹3.0 - ₹4.8 LPA',
            'location': 'Lucknow / Noida',
            'skills': ['Basic Electronics', 'PCB Design', 'Proteus / KiCad', 'Arduino & Microcontrollers', 'Circuit Debugging'],
            'vacancies': 6,
            'badge_color': 'danger',
            'icon': 'fa-microchip'
        },
        {
            'id': 'fashion-textile',
            'title': 'Digital Textile & Fashion CAD Designer',
            'category': 'Design & Fashion',
            'eligibility': 'Diploma / Degree in Fashion or Textile Design',
            'passing_years': '2024, 2025, 2026',
            'experience': 'Fresher (0 - 1 Yr)',
            'package': '₹2.4 - ₹3.8 LPA',
            'location': 'Lucknow / Kanpur / Delhi NCR',
            'skills': ['CorelDRAW', 'Adobe Photoshop', 'Pattern Making', 'Digital Textile Printing', 'Fabric Knowledge'],
            'vacancies': 5,
            'badge_color': 'danger',
            'icon': 'fa-tshirt'
        },
        {
            'id': 'tech-support',
            'title': 'IT Technical Support & Operations Trainee',
            'category': 'IT Infrastructure',
            'eligibility': 'Any Graduate / B.Tech / BCA / Diploma',
            'passing_years': '2024, 2025, 2026',
            'experience': 'Fresher (0 - 1 Yr)',
            'package': '₹2.4 - ₹3.6 LPA',
            'location': 'Lucknow / Remote',
            'skills': ['Basic Computer Hardware', 'Networking Basics', 'Windows / Linux OS', 'Troubleshooting', 'Communication'],
            'vacancies': 15,
            'badge_color': 'danger',
            'icon': 'fa-headset'
        },
    ]

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        qualification = request.POST.get('qualification', 'B.Tech').strip()
        branch = request.POST.get('branch', '').strip()
        passing_year = request.POST.get('passing_year', '2026').strip()
        job_role = request.POST.get('job_role', 'Fresher Job Application').strip()
        college_or_city = request.POST.get('college_or_city', '').strip()

        is_ajax = (request.headers.get('x-requested-with') == 'XMLHttpRequest' or 
                   request.POST.get('is_ajax') == '1')

        if not name:
            msg = "Kripya apna poora naam (Full Name) enter karein."
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': msg}, status=400)
            messages.error(request, msg)
            return render(request, 'jobs_for_freshers.html', {'fresher_jobs': fresher_jobs})

        is_valid_phone, phone_result = validate_indian_phone(phone)
        if not is_valid_phone:
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': phone_result}, status=400)
            messages.error(request, phone_result)
            return render(request, 'jobs_for_freshers.html', {'fresher_jobs': fresher_jobs})

        stream_desc = f"Fresher Job: {job_role} | {qualification} ({branch}) - Passout: {passing_year}"

        PopUpLead.objects.create(
            name=name,
            phone=phone_result,
            email=email,
            lead_type='job_seeking',
            branch_or_stream=stream_desc,
            college_or_city=college_or_city,
        )

        success_msg = f"Badhai ho {name}! Aapka Fresher Job application ({job_role}) ke liye safaltapoorvak submit ho gaya hai. Maurya Technical Placement Cell aapse jald hi call ({phone_result}) par sampark karegi."

        if is_ajax:
            return JsonResponse({'status': 'success', 'message': success_msg})

        messages.success(request, success_msg)
        return redirect('jobs_for_freshers')

    selected_role = request.GET.get('role', '').strip()
    return render(request, 'jobs_for_freshers.html', {
        'fresher_jobs': fresher_jobs,
        'selected_role': selected_role,
    })



def python_web_design_redirect(request):
    return redirect('course_detail', slug='python-web-design')


def _ensure_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def _mask_email(email):
    local, _, domain = (email or '').partition('@')
    if len(local) <= 2:
        masked_local = local[:1] + '***'
    else:
        masked_local = local[:2] + '***' + local[-1:]
    return f"{masked_local}@{domain}" if domain else email


def _mask_phone(phone):
    digits = re.sub(r'\D', '', phone or '')
    if len(digits) == 10:
        return f"+91 {digits[:2]}******{digits[-2:]}"
    return phone


def _get_session_temp_photo(request, session_key):
    token = request.POST.get('temp_photo_token') or request.session.get('reg_temp_photo_token')
    if not token:
        return None
    try:
        uuid.UUID(str(token))
    except ValueError:
        return None
    return TempUploadedPhoto.objects.filter(token=token, session_key=session_key).first()


def _clear_session_temp_photos(request, session_key):
    for item in TempUploadedPhoto.objects.filter(session_key=session_key):
        item.delete_with_file()
    request.session.pop('reg_temp_photo_token', None)


def _save_temp_photo_for_session(request, session_key, clean_file, safe_name, content_type=''):
    _clear_session_temp_photos(request, session_key)
    temp_obj = TempUploadedPhoto(
        session_key=session_key,
        original_name=safe_name,
        content_type=content_type or '',
        file_size=clean_file.size,
    )
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    temp_obj.file.save(unique_name, clean_file, save=False)
    temp_obj.save()
    request.session['reg_temp_photo_token'] = str(temp_obj.token)
    return temp_obj


def temp_photo_ajax_upload(request):
    """Validates and stores a temporary profile photo via AJAX so it survives validation/page reloads."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    session_key = _ensure_session_key(request)
    TempUploadedPhoto.cleanup_expired(30)

    uploaded = request.FILES.get('photo')
    if not uploaded:
        return JsonResponse({'status': 'error', 'message': 'Please select an image file.'}, status=400)

    is_valid, result, safe_name = validate_uploaded_image(uploaded)
    if not is_valid:
        return JsonResponse({'status': 'error', 'message': result}, status=400)

    temp_obj = _save_temp_photo_for_session(
        request, session_key, result, safe_name, getattr(uploaded, 'content_type', '')
    )
    return JsonResponse({
        'status': 'success',
        'token': str(temp_obj.token),
        'filename': safe_name,
        'size': temp_obj.file_size,
        'preview_url': reverse('temp_photo_preview', args=[temp_obj.token]),
    })


def temp_photo_preview(request, token):
    """Streams a temporary uploaded photo strictly to the owning session."""
    session_key = request.session.session_key
    if not session_key:
        raise Http404("Preview not found")

    temp_obj = TempUploadedPhoto.objects.filter(token=token, session_key=session_key).first()
    file_field = temp_obj.file if temp_obj else None
    filename = temp_obj.original_name if temp_obj else ''

    if not file_field:
        pending = PendingRegistration.objects.filter(token=token, session_key=session_key).first()
        if pending and pending.temp_photo:
            file_field = pending.temp_photo
            filename = pending.temp_photo_name or 'photo.jpg'

    if not file_field:
        raise Http404("Preview not found")

    ext = os.path.splitext(filename.lower())[1]
    content_type = 'image/png' if ext == '.png' else 'image/jpeg'
    file_field.open('rb')
    response = FileResponse(file_field, content_type=content_type)
    response['Cache-Control'] = 'no-store, private'
    response['X-Content-Type-Options'] = 'nosniff'
    return response


def _build_registration_context(
    form,
    step='form',
    pending=None,
    temp_photo_obj=None,
    error_summary='',
    recaptcha_error='',
    otp_error='',
    otp_status='',
):
    email_configured, email_mode, email_missing_msg = is_email_provider_configured()
    sms_configured, sms_provider = is_sms_gateway_configured()
    expiry_seconds = getattr(settings, 'OTP_EXPIRY_SECONDS', 300)
    cooldown_seconds = getattr(settings, 'OTP_RESEND_COOLDOWN_SECONDS', 60)

    temp_photo_token = ''
    temp_photo_url = ''
    temp_photo_name = ''
    if pending and pending.temp_photo:
        temp_photo_token = str(pending.token)
        temp_photo_url = reverse('temp_photo_preview', args=[pending.token])
        temp_photo_name = pending.temp_photo_name or os.path.basename(pending.temp_photo.name)
    elif temp_photo_obj and temp_photo_obj.file:
        temp_photo_token = str(temp_photo_obj.token)
        temp_photo_url = reverse('temp_photo_preview', args=[temp_photo_obj.token])
        temp_photo_name = temp_photo_obj.original_name

    cooldown_remaining = 0
    otp_remaining_seconds = 0
    if pending:
        now = timezone.now()
        if pending.email_otp_sent_at:
            elapsed = int((now - pending.email_otp_sent_at).total_seconds())
            cooldown_remaining = max(0, cooldown_seconds - elapsed)
        if pending.email_otp_expires_at:
            otp_remaining_seconds = max(0, int((pending.email_otp_expires_at - now).total_seconds()))

    return {
        'form': form,
        'step': step,
        'pending': pending,
        'error_summary': error_summary,
        'recaptcha_error': recaptcha_error,
        'otp_error': otp_error,
        'otp_status': otp_status,
        'temp_photo_token': temp_photo_token,
        'temp_photo_url': temp_photo_url,
        'temp_photo_name': temp_photo_name,
        'email_configured': email_configured,
        'email_mode': email_mode,
        'email_missing_msg': email_missing_msg,
        'sms_configured': sms_configured,
        'sms_provider': sms_provider,
        'recaptcha_test_mode': is_recaptcha_test_mode(),
        'otp_expiry_minutes': max(1, expiry_seconds // 60),
        'resend_cooldown_seconds': cooldown_seconds,
        'cooldown_remaining': cooldown_remaining,
        'otp_remaining_seconds': otp_remaining_seconds,
        'masked_email': _mask_email(pending.email) if pending else '',
        'masked_phone': _mask_phone(pending.phone) if pending else '',
        'max_photo_mb': getattr(settings, 'MAX_PROFILE_PHOTO_SIZE_MB', 2),
        'courses': TrainingCourse.objects.filter(is_active=True),
    }


def _send_pending_otps(pending, request_ip):
    """Generates and dispatches Email OTP (and SMS OTP if configured) for a PendingRegistration."""
    expiry_seconds = getattr(settings, 'OTP_EXPIRY_SECONDS', 300)
    sms_configured, _ = is_sms_gateway_configured()

    email_otp = generate_otp(6)
    pending.set_email_otp(email_otp, expiry_seconds=expiry_seconds)
    email_sent, email_mode, email_msg = send_email_otp(
        pending.email, email_otp, purpose='registration', recipient_name=pending.full_name
    )
    if not email_sent:
        return False, email_msg, False, ''

    sms_sent = False
    sms_msg = ''
    if sms_configured:
        phone_otp = generate_otp(6)
        pending.set_phone_otp(phone_otp, expiry_seconds=expiry_seconds)
        sms_sent, sms_msg = send_sms_otp(pending.phone, phone_otp)
        if not sms_sent:
            security_logger.warning(
                "SMS OTP delivery failed for pending=%s phone=%s IP=%s: %s",
                pending.token, pending.phone, request_ip, sms_msg
            )
            return False, sms_msg, False, sms_msg

    pending.save()
    return True, email_msg, sms_sent, sms_msg


def registration(request):
    session_key = _ensure_session_key(request)
    TempUploadedPhoto.cleanup_expired(30)
    PendingRegistration.cleanup_expired()

    client_ip = get_client_ip(request)
    max_attempts = getattr(settings, 'OTP_MAX_ATTEMPTS', 5)
    cooldown_seconds = getattr(settings, 'OTP_RESEND_COOLDOWN_SECONDS', 60)
    rate_max = getattr(settings, 'REGISTRATION_RATE_LIMIT_MAX', 5)
    rate_window = getattr(settings, 'REGISTRATION_RATE_LIMIT_WINDOW', 900)

    if request.method == 'POST':
        action = (request.POST.get('reg_action') or 'submit_step1').strip()

        # 1. Remove preserved temp photo
        if action == 'remove_temp_photo':
            _clear_session_temp_photos(request, session_key)
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'success'})
            form = RegistrationForm(request.POST)
            return render(
                request,
                'registration.html',
                _build_registration_context(form, step='form'),
            )

        # 2. Return from Step 2 (OTP) back to Step 1 while preserving uploaded photo & form values
        if action == 'edit_details':
            pending_token = request.POST.get('pending_token') or request.session.get('pending_reg_token')
            pending = None
            if pending_token:
                pending = PendingRegistration.objects.filter(
                    token=pending_token, session_key=session_key
                ).first()
            temp_photo_obj = None
            initial_data = {}
            if pending:
                initial_data = {
                    'full_name': pending.full_name,
                    'email': pending.email,
                    'phone': pending.phone,
                }
                if pending.temp_photo:
                    pending.temp_photo.open('rb')
                    photo_bytes = pending.temp_photo.read()
                    pending.temp_photo.close()
                    photo_name = pending.temp_photo_name or os.path.basename(pending.temp_photo.name)
                    temp_photo_obj = _save_temp_photo_for_session(
                        request, session_key, ContentFile(photo_bytes, name=photo_name), photo_name
                    )
                pending.delete_with_file()
            request.session.pop('pending_reg_token', None)
            form = RegistrationForm(initial=initial_data)
            return render(
                request,
                'registration.html',
                _build_registration_context(form, step='form', temp_photo_obj=temp_photo_obj),
            )

        # 3. Resend OTP in Step 2
        if action == 'resend_otp':
            pending_token = request.POST.get('pending_token') or request.session.get('pending_reg_token')
            pending = (
                PendingRegistration.objects.filter(token=pending_token, session_key=session_key).first()
                if pending_token else None
            )
            if not pending or pending.expires_at < timezone.now():
                if pending:
                    pending.delete_with_file()
                request.session.pop('pending_reg_token', None)
                form = RegistrationForm()
                return render(
                    request,
                    'registration.html',
                    _build_registration_context(
                        form,
                        step='form',
                        error_summary="Your registration verification session expired. Please fill in your details again.",
                    ),
                )

            allowed_ip, retry_ip = check_rate_limit(f"reg_resend_ip:{client_ip}", rate_max, rate_window)
            allowed_email, retry_email = check_rate_limit(f"reg_resend_email:{pending.email}", 5, rate_window)
            if not allowed_ip or not allowed_email:
                wait_secs = max(retry_ip, retry_email)
                security_logger.warning("Registration OTP resend rate limited for email=%s IP=%s", pending.email, client_ip)
                return render(
                    request,
                    'registration.html',
                    _build_registration_context(
                        RegistrationForm(),
                        step='verify_otp',
                        pending=pending,
                        otp_error=f"Too many OTP requests. Please try again in {wait_secs} seconds.",
                    ),
                )

            if pending.resend_count >= 5:
                return render(
                    request,
                    'registration.html',
                    _build_registration_context(
                        RegistrationForm(),
                        step='verify_otp',
                        pending=pending,
                        otp_error="Maximum OTP resend limit reached for this session. Please click 'Edit Details' and start again.",
                    ),
                )

            now = timezone.now()
            if pending.email_otp_sent_at:
                elapsed = int((now - pending.email_otp_sent_at).total_seconds())
                if elapsed < cooldown_seconds:
                    remaining = cooldown_seconds - elapsed
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error=f"Please wait {remaining} seconds before requesting a new OTP.",
                        ),
                    )

            pending.resend_count += 1
            ok, msg, _sms_ok, _sms_msg = _send_pending_otps(pending, client_ip)
            if not ok:
                return render(
                    request,
                    'registration.html',
                    _build_registration_context(
                        RegistrationForm(),
                        step='verify_otp',
                        pending=pending,
                        otp_error=msg,
                    ),
                )

            return render(
                request,
                'registration.html',
                _build_registration_context(
                    RegistrationForm(),
                    step='verify_otp',
                    pending=pending,
                    otp_status="A fresh 6-digit verification OTP has been sent.",
                ),
            )

        # 4. Verify OTP & Complete Account Activation (Step 2)
        if action == 'verify_otp':
            pending_token = request.POST.get('pending_token') or request.session.get('pending_reg_token')
            pending = (
                PendingRegistration.objects.filter(token=pending_token, session_key=session_key).first()
                if pending_token else None
            )
            if not pending or pending.expires_at < timezone.now():
                if pending:
                    pending.delete_with_file()
                request.session.pop('pending_reg_token', None)
                return render(
                    request,
                    'registration.html',
                    _build_registration_context(
                        RegistrationForm(),
                        step='form',
                        error_summary="Your OTP verification session expired. Please register again.",
                    ),
                )

            allowed_verify, retry_verify = check_rate_limit(f"reg_verify_ip:{client_ip}", 15, rate_window)
            if not allowed_verify:
                security_logger.warning("OTP verify rate limit hit IP=%s email=%s", client_ip, pending.email)
                return render(
                    request,
                    'registration.html',
                    _build_registration_context(
                        RegistrationForm(),
                        step='verify_otp',
                        pending=pending,
                        otp_error=f"Too many verification attempts. Please wait {retry_verify} seconds.",
                    ),
                )

            now = timezone.now()
            sms_configured, _ = is_sms_gateway_configured()
            entered_email_otp = (request.POST.get('email_otp') or '').strip()
            entered_phone_otp = (request.POST.get('phone_otp') or '').strip()

            # Check Email OTP
            if not pending.is_email_verified:
                if not pending.email_otp_expires_at or pending.email_otp_expires_at < now:
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error="Email OTP has expired. Please click 'Resend OTP' to receive a new code.",
                        ),
                    )
                if pending.email_otp_attempts >= max_attempts:
                    security_logger.warning("Email OTP locked due to max attempts email=%s IP=%s", pending.email, client_ip)
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error="Maximum Email OTP attempts exceeded. Please click 'Resend OTP' for a new code.",
                        ),
                    )
                if not entered_email_otp or not pending.check_email_otp(entered_email_otp):
                    pending.email_otp_attempts += 1
                    pending.save(update_fields=['email_otp_attempts', 'updated_at'])
                    remaining = max(0, max_attempts - pending.email_otp_attempts)
                    security_logger.warning(
                        "Invalid Email OTP attempt (%s/%s) email=%s IP=%s",
                        pending.email_otp_attempts, max_attempts, pending.email, client_ip
                    )
                    err = (
                        f"Invalid Email OTP. {remaining} attempt(s) remaining."
                        if remaining > 0
                        else "Maximum Email OTP attempts exceeded. Please request a new OTP."
                    )
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error=err,
                        ),
                    )
                pending.is_email_verified = True
                pending.save(update_fields=['is_email_verified', 'updated_at'])

            # Check Mobile OTP when SMS gateway is configured
            if sms_configured and not pending.is_phone_verified:
                if not pending.phone_otp_expires_at or pending.phone_otp_expires_at < now:
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error="Mobile OTP has expired. Please click 'Resend OTP' to receive a new code.",
                        ),
                    )
                if pending.phone_otp_attempts >= max_attempts:
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error="Maximum Mobile OTP attempts exceeded. Please request a new OTP.",
                        ),
                    )
                if not entered_phone_otp or not pending.check_phone_otp(entered_phone_otp):
                    pending.phone_otp_attempts += 1
                    pending.save(update_fields=['phone_otp_attempts', 'updated_at'])
                    remaining = max(0, max_attempts - pending.phone_otp_attempts)
                    security_logger.warning(
                        "Invalid Mobile OTP attempt (%s/%s) phone=%s IP=%s",
                        pending.phone_otp_attempts, max_attempts, pending.phone, client_ip
                    )
                    err = (
                        f"Invalid Mobile OTP. {remaining} attempt(s) remaining."
                        if remaining > 0
                        else "Maximum Mobile OTP attempts exceeded. Please request a new OTP."
                    )
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='verify_otp',
                            pending=pending,
                            otp_error=err,
                        ),
                    )
                pending.is_phone_verified = True
                pending.save(update_fields=['is_phone_verified', 'updated_at'])

            # Finalize atomic registration creation
            with transaction.atomic():
                if Registration.objects.filter(email__iexact=pending.email).exists():
                    pending.delete_with_file()
                    request.session.pop('pending_reg_token', None)
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='form',
                            error_summary="This email address is already registered. Please log in.",
                        ),
                    )
                if Registration.objects.filter(phone=pending.phone).exists():
                    pending.delete_with_file()
                    request.session.pop('pending_reg_token', None)
                    return render(
                        request,
                        'registration.html',
                        _build_registration_context(
                            RegistrationForm(),
                            step='form',
                            error_summary="This mobile number is already registered. Please log in.",
                        ),
                    )

                reg = Registration(
                    full_name=pending.full_name,
                    email=pending.email,
                    phone=pending.phone,
                    password=pending.password_hash,
                    is_email_verified=pending.is_email_verified,
                    is_phone_verified=pending.is_phone_verified,
                    is_active=True,
                )
                if pending.temp_photo:
                    pending.temp_photo.open('rb')
                    photo_bytes = pending.temp_photo.read()
                    pending.temp_photo.close()
                    photo_name = pending.temp_photo_name or os.path.basename(pending.temp_photo.name)
                    reg.photo.save(f"{uuid.uuid4().hex}_{photo_name}", ContentFile(photo_bytes), save=False)
                reg.save()
                pending.delete_with_file()

            _clear_session_temp_photos(request, session_key)
            request.session.pop('pending_reg_token', None)
            security_logger.info("Student account verified and created id=%s email=%s IP=%s", reg.id, reg.email, client_ip)
            messages.success(
                request,
                f"Congratulations {reg.full_name}! Your account has been verified and activated. Please log in with your Email/Mobile and Password."
            )
            return redirect('student_login')

        # 5. Step 1 Form Submission (Validate details + preserve photo + send OTP)
        honeypot = (request.POST.get('website') or '').strip()
        if honeypot:
            security_logger.warning("Registration honeypot triggered from IP=%s", client_ip)
            form = RegistrationForm(request.POST)
            return render(
                request,
                'registration.html',
                _build_registration_context(
                    form,
                    step='form',
                    error_summary="Unable to verify your submission. Please try again.",
                ),
            )

        allowed_ip, retry_ip = check_rate_limit(f"reg_step1_ip:{client_ip}", rate_max, rate_window)
        if not allowed_ip:
            security_logger.warning("Registration Step 1 rate limit exceeded IP=%s", client_ip)
            form = RegistrationForm(request.POST)
            return render(
                request,
                'registration.html',
                _build_registration_context(
                    form,
                    step='form',
                    error_summary=f"Too many registration attempts from your network. Please try again in {max(1, retry_ip // 60)} minute(s).",
                ),
            )

        # Preserve valid uploaded photo immediately BEFORE checking other fields
        temp_photo_obj = _get_session_temp_photo(request, session_key)
        uploaded_photo = request.FILES.get('photo')
        if uploaded_photo:
            img_ok, img_res, safe_name = validate_uploaded_image(uploaded_photo)
            if img_ok:
                temp_photo_obj = _save_temp_photo_for_session(
                    request, session_key, img_res, safe_name, getattr(uploaded_photo, 'content_type', '')
                )

        form = RegistrationForm(request.POST, request.FILES)
        captcha_ok = verify_recaptcha(request)
        recaptcha_error = "" if captcha_ok else "Please complete the Google reCAPTCHA verification."

        if not form.is_valid() or not captcha_ok:
            security_logger.info(
                "Registration validation failed IP=%s errors=%s captcha_ok=%s",
                client_ip, list(form.errors.keys()), captcha_ok
            )
            return render(
                request,
                'registration.html',
                _build_registration_context(
                    form,
                    step='form',
                    temp_photo_obj=temp_photo_obj,
                    error_summary="Please correct the highlighted fields before submitting.",
                    recaptcha_error=recaptcha_error,
                ),
            )

        email = form.cleaned_data['email']
        phone = form.cleaned_data['phone']
        full_name = form.cleaned_data['full_name']
        password = form.cleaned_data['password']

        allowed_email, retry_email = check_rate_limit(f"reg_email:{email}", 5, rate_window)
        allowed_phone, retry_phone = check_rate_limit(f"reg_phone:{phone}", 5, rate_window)
        if not allowed_email or not allowed_phone:
            wait_secs = max(retry_email, retry_phone)
            security_logger.warning("Registration target rate limit hit email=%s phone=%s IP=%s", email, phone, client_ip)
            return render(
                request,
                'registration.html',
                _build_registration_context(
                    form,
                    step='form',
                    temp_photo_obj=temp_photo_obj,
                    error_summary=f"Too many OTP requests for this email/mobile. Please wait {wait_secs} seconds.",
                ),
            )

        # Clean up any prior unverified pending record for this session/email/phone
        for old_pending in PendingRegistration.objects.filter(
            Q(session_key=session_key) | Q(email__iexact=email) | Q(phone=phone)
        ):
            old_pending.delete_with_file()

        now = timezone.now()
        pending = PendingRegistration(
            session_key=session_key,
            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=make_password(password),
            ip_address=client_ip,
            expires_at=now + timedelta(minutes=30),
        )

        if temp_photo_obj and temp_photo_obj.file:
            temp_photo_obj.file.open('rb')
            photo_bytes = temp_photo_obj.file.read()
            temp_photo_obj.file.close()
            pending.temp_photo_name = temp_photo_obj.original_name
            pending.temp_photo.save(
                f"{uuid.uuid4().hex}_{temp_photo_obj.original_name}",
                ContentFile(photo_bytes),
                save=False,
            )

        ok, msg, _sms_ok, _sms_msg = _send_pending_otps(pending, client_ip)
        if not ok:
            pending.delete_with_file()
            return render(
                request,
                'registration.html',
                _build_registration_context(
                    form,
                    step='form',
                    temp_photo_obj=temp_photo_obj,
                    error_summary=msg,
                ),
            )

        _clear_session_temp_photos(request, session_key)
        request.session['pending_reg_token'] = str(pending.token)

        return render(
            request,
            'registration.html',
            _build_registration_context(
                RegistrationForm(),
                step='verify_otp',
                pending=pending,
                otp_status=msg,
            ),
        )

    # GET Request: Check if user has an active pending verification in session or show Step 1
    pending = None
    pending_token = request.session.get('pending_reg_token')
    if pending_token and request.GET.get('restart') != '1':
        pending = PendingRegistration.objects.filter(
            token=pending_token, session_key=session_key, expires_at__gte=timezone.now()
        ).first()
    if pending:
        return render(
            request,
            'registration.html',
            _build_registration_context(RegistrationForm(), step='verify_otp', pending=pending),
        )

    temp_photo_obj = _get_session_temp_photo(request, session_key)
    form = RegistrationForm()
    return render(
        request,
        'registration.html',
        _build_registration_context(form, step='form', temp_photo_obj=temp_photo_obj),
    )


def gallery(request):
    album = request.GET.get('album', '').strip()
    year = request.GET.get('year', '').strip()
    branch = request.GET.get('branch', '').strip()

    all_albums = list(
        GalleryAlbum.objects.filter(is_active=True)
        .prefetch_related('photos')
        .order_by('display_order', 'id')
    )
    year_albums = [a for a in all_albums if a.album_type in ('year_album', 'both')]
    collection_albums = [a for a in all_albums if a.album_type in ('collection', 'both')]

    collections_map = {}
    for alb in all_albums:
        active_photos = [p for p in alb.photos.all() if p.is_active]
        if active_photos:
            collections_map[alb.slug] = {
                'title': alb.title,
                'bannerColor': alb.banner_color or '#7A0C0C',
                'targetSlug': alb.slug,
                'photos': [
                    {
                        'src': p.photo_src,
                        'tag': p.tag,
                        'desc': p.caption,
                    }
                    for p in active_photos
                ],
            }

    for alb in all_albums:
        if alb.slug not in collections_map and alb.target_collection_slug in collections_map:
            target = collections_map[alb.target_collection_slug]
            collections_map[alb.slug] = {
                'title': target['title'],
                'bannerColor': target['bannerColor'],
                'targetSlug': alb.target_collection_slug,
                'photos': target['photos'],
            }

    # Short aliases for existing URL query params (?year=2025, ?album=mou, etc.)
    for short_key, full_key in (
        ('2026', '2026-gallery'),
        ('2025', '2025-gallery'),
        ('2024', '2024-gallery'),
        ('2023', '2023-gallery'),
        ('2022', '2022-gallery'),
        ('mou', 'mou-with-college'),
    ):
        if full_key in collections_map and short_key not in collections_map:
            collections_map[short_key] = collections_map[full_key]

    return render(request, 'gallery.html', {
        'selected_album': album,
        'selected_year': year,
        'selected_branch': branch,
        'year_albums': year_albums,
        'collection_albums': collection_albums,
        'collections_data': collections_map,
    })


def placements(request):
    placement_list = Placement.objects.all().order_by('display_order', '-placed_year', '-created_at')
    return render(request, 'placements.html', {'placements': placement_list})


def offer_letters(request):
    achievements = OfferLetterAchievement.objects.filter(is_active=True).order_by('display_order', '-created_at', 'id')
    return render(request, 'offer_letters.html', {'offer_letters': achievements})


def job_fair(request):
    job_fair_photos = JobFairPhoto.objects.filter(is_active=True).order_by('display_order', 'id')
    return render(request, 'job_fair.html', {'job_fair_photos': job_fair_photos})


def verify_certificate(request):
    form = CertificateSearchForm(request.GET or None)
    certificate = None
    skill_certificate = None
    searched = False
    query = request.GET.get('certificate_number', '').strip()

    if query:
        searched = True
        certificate = Certificate.objects.filter(certificate_number__iexact=query).first()
        if not certificate:
            certificate = Certificate.objects.filter(certificate_number__icontains=query).first()
        if not certificate:
            skill_certificate = (
                SkillTestCertificate.objects.select_related('test', 'result', 'student_profile')
                .filter(certificate_id__iexact=query, is_valid=True)
                .first()
            )
            if not skill_certificate:
                skill_certificate = (
                    SkillTestCertificate.objects.select_related('test', 'result', 'student_profile')
                    .filter(certificate_id__icontains=query, is_valid=True)
                    .first()
                )

    return render(request, 'verify_certificate.html', {
        'form': form,
        'certificate': certificate,
        'skill_certificate': skill_certificate,
        'searched': searched,
        'query': query,
    })


def verify_skill_certificate_direct(request, certificate_id):
    """Direct public verification page for an Online Skill Test Certificate ID."""
    clean_id = (certificate_id or '').strip()
    skill_certificate = (
        SkillTestCertificate.objects.select_related('test', 'result', 'student_profile')
        .filter(certificate_id__iexact=clean_id, is_valid=True)
        .first()
    )
    form = CertificateSearchForm(initial={'certificate_number': clean_id})
    return render(request, 'verify_certificate.html', {
        'form': form,
        'certificate': None,
        'skill_certificate': skill_certificate,
        'searched': True,
        'query': clean_id,
    })


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if not verify_recaptcha(request):
            messages.error(request, "Please verify that you are not a robot (Google CAPTCHA required).")
        elif form.is_valid():
            form.save()
            messages.success(request, "Thank you for contacting Maurya Technical! We have received your query and will reply soon.")
            return redirect('contact')
        else:
            messages.error(request, "There was an error submitting your query.")
    else:
        form = ContactForm()

    branches_list = Branch.objects.all()
    return render(request, 'contact.html', {'form': form, 'branches': branches_list})


def blogs(request):
    posts = BlogPost.objects.all().order_by('-created_at')
    developed_projects = DevelopedProject.objects.filter(is_active=True).order_by('display_order', 'id')
    return render(request, 'blogs.html', {'posts': posts, 'developed_projects': developed_projects})


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    recent_posts = BlogPost.objects.exclude(id=post.id).order_by('-created_at')[:5]
    return render(request, 'blog_detail.html', {'post': post, 'recent_posts': recent_posts})


def services(request):
    return render(request, 'services.html')


def _get_safe_next_url(request):
    raw_next = (request.POST.get('next') or request.GET.get('next') or '').strip()
    if raw_next and url_has_allowed_host_and_scheme(
        raw_next,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return raw_next
    return ''


def student_login(request):
    safe_next = _get_safe_next_url(request)

    # If already logged in as active verified student, redirect directly to next or student dashboard
    existing_student_id = request.session.get('student_id')
    if existing_student_id:
        active_student = Registration.objects.filter(
            id=existing_student_id, is_active=True, is_email_verified=True
        ).first()
        if active_student:
            return redirect(safe_next or 'student_dashboard')
        request.session.pop('student_id', None)
        request.session.pop('student_name', None)

    if request.method == 'POST':
        client_ip = get_client_ip(request)
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        allowed, retry_after = check_rate_limit(f"student_login_ip:{client_ip}", 15, 900)
        if not allowed:
            security_logger.warning("Student login rate limit hit IP=%s username=%s", client_ip, username)
            messages.error(
                request,
                f"Too many login attempts. Please wait {max(1, retry_after // 60)} minute(s) before trying again."
            )
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        if not username or not password:
            messages.error(request, "Please enter both your Email / Mobile Number and Password.")
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        # Check if faculty ID was entered here by mistake
        if username.upper().startswith('MT') and ('FAC' in username.upper() or username.upper() in ['MT2345', 'MT101']):
            faculty = Faculty.objects.filter(is_active=True).filter(
                Q(faculty_id__iexact=username) | Q(phone=username) | Q(email__iexact=username)
            ).first()
            if faculty and faculty.check_password(password):
                request.session.cycle_key()
                request.session['faculty_id'] = faculty.faculty_id
                request.session['faculty_name'] = faculty.name
                messages.success(request, f"Welcome to Faculty Portal, {faculty.name}!")
                return redirect('faculty_dashboard')
            else:
                messages.warning(request, "You are trying to log in with a Faculty account. Please click on the 'Faculty Login' tab.")
                return redirect('faculty_login')

        # Normalize phone if digits-only/phone input, otherwise match email case-insensitively
        phone_ok, normalized_phone = validate_indian_phone(username)
        lookup_q = Q(email__iexact=username)
        if phone_ok:
            lookup_q = lookup_q | Q(phone=normalized_phone)

        student = Registration.objects.filter(lookup_q).order_by('-is_email_verified', '-created_at').first()

        if not student:
            security_logger.warning("Failed student login (unknown account) identifier=%s IP=%s", username, client_ip)
            messages.error(request, "Invalid Email/Mobile Number or Password. Please check your credentials or register first.")
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        if not student.is_active:
            security_logger.warning("Blocked login for inactive student id=%s IP=%s", student.id, client_ip)
            messages.error(request, "Your student account is currently inactive. Please contact Maurya Technical support.")
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        if not student.is_email_verified:
            security_logger.warning("Blocked login for unverified student id=%s email=%s IP=%s", student.id, student.email, client_ip)
            messages.error(request, "Your email address is not verified yet. Please complete OTP verification during registration.")
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        if not student.password:
            security_logger.warning("Login blocked for student without password id=%s IP=%s", student.id, client_ip)
            messages.error(request, "No password is set for this account. Please click 'Forgot Password' to set a secure password via Email OTP.")
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        if not student.check_password(password):
            security_logger.warning("Failed student login (wrong password) id=%s email=%s IP=%s", student.id, student.email, client_ip)
            messages.error(request, "Invalid Email/Mobile Number or Password. Click 'Forgot Password' if you need to reset it.")
            return render(request, 'student_login.html', {'entered_username': username, 'next_url': safe_next})

        request.session.cycle_key()
        request.session['student_id'] = student.id
        request.session['student_name'] = student.full_name
        security_logger.info("Student login successful id=%s email=%s IP=%s", student.id, student.email, client_ip)
        messages.success(request, f"Welcome {student.full_name}! Successfully logged into Maurya Student Portal.")
        return redirect(safe_next or 'student_dashboard')

    return render(request, 'student_login.html', {'next_url': safe_next})


def student_dashboard(request):
    student_id = request.session.get('student_id')
    if not student_id:
        messages.info(request, "Please log in with your registered Email address to access the Student Portal.")
        return redirect('student_login')

    student = Registration.objects.filter(id=student_id, is_active=True, is_email_verified=True).first()
    if not student:
        request.session.pop('student_id', None)
        request.session.pop('student_name', None)
        messages.error(request, "Your session is invalid or your account is not verified. Please log in again.")
        return redirect('student_login')

    # Handle Daily Lab Attendance Punch In / Punch Out (POST)
    today = timezone.localdate()
    today_attendance = StudentAttendance.objects.filter(student=student, date=today).first()

    if request.method == 'POST' and request.POST.get('action') == 'punch_attendance':
        punch_type = request.POST.get('punch_type')
        now_time = timezone.localtime().time()
        client_ip = get_client_ip(request)

        if punch_type == 'in':
            if not today_attendance:
                status = 'late' if now_time.hour >= 11 and now_time.minute > 30 else 'present'
                today_attendance = StudentAttendance.objects.create(
                    student=student,
                    date=today,
                    punch_in=now_time,
                    status=status,
                    ip_address=client_ip,
                    remarks="Student Daily Lab Self Punch-In via Portal"
                )
                messages.success(request, f"✓ Punch-In successful at {now_time.strftime('%I:%M %p')}! Today's attendance recorded.")
            else:
                messages.info(request, f"You have already punched in today at {today_attendance.punch_in.strftime('%I:%M %p')}.")

        elif punch_type == 'out':
            if today_attendance:
                today_attendance.punch_out = now_time
                today_attendance.save()
                messages.success(request, f"✓ Punch-Out recorded at {now_time.strftime('%I:%M %p')}! Good job on today's lab training.")
            else:
                messages.warning(request, "Please Punch-In first to begin today's lab session.")

        total_logs = StudentAttendance.objects.filter(student=student).count()
        present_logs = StudentAttendance.objects.filter(student=student, status__in=['present', 'late']).count()
        if total_logs > 0:
            student.attendance_percentage = min(100, int((present_logs / total_logs) * 100))
            student.save(update_fields=['attendance_percentage'])

        return redirect('student_dashboard')

    active_tab = request.GET.get('tab', '').strip()
    profile_form = None
    profile_error_summary = ''

    # Handle Student Profile Update (POST) - strictly scoped to logged-in student
    if request.method == 'POST' and request.POST.get('action') == 'update_profile':
        active_tab = 'profile'
        profile_form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if profile_form.is_valid():
            with transaction.atomic():
                updated_student = profile_form.save(commit=False)
                if profile_form.validated_photo_file is not None:
                    old_photo = student.photo
                    clean_file = profile_form.validated_photo_file
                    unique_name = f"{uuid.uuid4().hex}_{os.path.basename(clean_file.name)}"
                    updated_student.photo.save(unique_name, clean_file, save=False)
                    if old_photo and old_photo.name != updated_student.photo.name:
                        try:
                            old_photo.delete(save=False)
                        except Exception:
                            pass
                updated_student.save(update_fields=[
                    'full_name', 'phone', 'whatsapp_number', 'college', 'branch', 'dob', 'city', 'photo'
                ])
            request.session['student_name'] = updated_student.full_name
            messages.success(request, "Your profile and settings have been updated successfully!")
            return redirect(f"{reverse('student_dashboard')}?tab=profile")
        else:
            profile_error_summary = "Please correct the highlighted profile fields before saving."

    if profile_form is None:
        profile_form = StudentProfileForm(instance=student)

    # Certificates linked to this student
    certificates = Certificate.objects.filter(student=student, is_valid=True)
    if not certificates:
        certificates = Certificate.objects.filter(student_name__iexact=student.full_name, is_valid=True)

    completed_certificates = [c for c in certificates if c.is_completed]
    pending_certificates = [c for c in certificates if not c.is_completed]

    recent_attendances = StudentAttendance.objects.filter(student=student).order_by('-date')[:30]
    total_attended_days = StudentAttendance.objects.filter(student=student, status__in=['present', 'late']).count()

    return render(request, 'student_dashboard.html', {
        'student': student,
        'profile_form': profile_form,
        'profile_error_summary': profile_error_summary,
        'active_tab': active_tab,
        'max_photo_mb': getattr(settings, 'MAX_PROFILE_PHOTO_SIZE_MB', 2),
        'certificates': certificates,
        'completed_certificates': completed_certificates,
        'pending_certificates': pending_certificates,
        'active_certificate': completed_certificates[0] if completed_certificates else (certificates[0] if certificates else None),
        'today_attendance': today_attendance,
        'recent_attendances': recent_attendances,
        'total_attended_days': total_attended_days,
        'today_date': today,
    })


def download_certificate_pdf(request, certificate_id):
    """
    Renders and streams the official Maurya Technical Certificate PDF.
    Accessible to logged in student or anyone with valid completed certificate ID.
    """
    certificate = get_object_or_404(Certificate, id=certificate_id, is_valid=True)

    # Check if course completed
    if not certificate.is_completed:
        messages.warning(request, "Your training is still ongoing. The certificate will be released upon completion.")
        return redirect('student_dashboard')

    from .certificate_generator import generate_maurya_certificate_pdf
    pdf_buffer = generate_maurya_certificate_pdf(certificate)

    action = request.GET.get('action', 'inline')
    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    
    filename = f"Maurya_Certificate_{certificate.certificate_number}.pdf"
    if action == 'download':
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
    else:
        response['Content-Disposition'] = f'inline; filename="{filename}"'

    return response


def student_logout(request):
    request.session.pop('student_id', None)
    request.session.pop('student_name', None)
    messages.success(request, "You have been logged out of the Student Portal successfully.")
    return redirect('student_login')



def faculty_login(request):
    # If already authenticated in session, go to dashboard
    if request.session.get('faculty_id'):
        return redirect('faculty_dashboard')

    if request.method == 'POST':
        faculty_id_input = request.POST.get('faculty_id', '').strip()
        password_input = request.POST.get('password', '').strip()

        faculty = Faculty.objects.filter(
            faculty_id__iexact=faculty_id_input,
            is_active=True
        ).first()

        # Also support login by registered phone number
        if not faculty:
            faculty = Faculty.objects.filter(
                phone=faculty_id_input,
                is_active=True
            ).first()

        if faculty and faculty.check_password(password_input):
            request.session['faculty_id'] = faculty.faculty_id
            request.session['faculty_name'] = faculty.name
            messages.success(request, f"Welcome to Maurya Faculty Portal, {faculty.name}!")
            return redirect('faculty_dashboard')
        else:
            messages.error(request, "Invalid Faculty ID or Password. Please try again or contact IT Admin.")

    return render(request, 'faculty_login.html')


def faculty_dashboard(request):
    faculty_id = request.session.get('faculty_id')
    if not faculty_id:
        messages.info(request, "Please log in with your Faculty ID to access the dashboard.")
        return redirect('faculty_login')

    faculty = get_object_or_404(Faculty, faculty_id=faculty_id, is_active=True)

    today = timezone.now().date()
    now_time = timezone.now().time()

    # Handle Today's Punch-In / Attendance
    if request.method == 'POST' and request.POST.get('action') == 'punch_in':
        att, created = FacultyAttendance.objects.get_or_create(
            faculty=faculty,
            date=today,
            defaults={'status': 'present', 'check_in': now_time}
        )
        if not created and not att.check_in:
            att.check_in = now_time
            att.status = 'present'
            att.save()
        messages.success(request, f"Attendance marked successfully! Punch-in time: {now_time.strftime('%I:%M %p')}")
        return redirect('faculty_dashboard')

    today_attendance = FacultyAttendance.objects.filter(faculty=faculty, date=today).first()

    # Monthly Attendance Calculation (Last 30 days / Current Month)
    first_day_of_month = today.replace(day=1)
    attendances_month = FacultyAttendance.objects.filter(faculty=faculty, date__gte=first_day_of_month)
    total_logged_days = attendances_month.count() or 1
    present_days = attendances_month.filter(status='present').count()
    leave_days = attendances_month.filter(status='leave').count()
    half_days = attendances_month.filter(status='half_day').count()
    absent_days = attendances_month.filter(status='absent').count()

    attendance_percentage = round((present_days / total_logged_days) * 100) if total_logged_days else 100

    # Recent Attendance History (Last 15 records)
    recent_attendances = FacultyAttendance.objects.filter(faculty=faculty).order_by('-date')[:15]

    # Salary Slips
    salary_slips = SalarySlip.objects.filter(faculty=faculty).order_by('-pay_date')
    if not salary_slips.exists():
        from decimal import Decimal
        import datetime
        sal = faculty.monthly_salary or Decimal('45000.00')
        SalarySlip.objects.create(
            faculty=faculty,
            month_year='August 2026',
            pay_date=datetime.date(2026, 9, 1),
            basic_salary=sal * Decimal('0.65'),
            hra=sal * Decimal('0.20'),
            special_allowance=sal * Decimal('0.15'),
            bonus=Decimal('2000.00'),
            pf_deduction=Decimal('1800.00'),
            tds_deduction=Decimal('1000.00'),
            other_deduction=Decimal('0.00'),
            net_salary=(sal + Decimal('2000.00') - Decimal('2800.00')),
            payment_mode='Bank Transfer (NEFT)',
            transaction_id='TXN-MT-202608-8858',
            status='paid'
        )
        SalarySlip.objects.create(
            faculty=faculty,
            month_year='July 2026',
            pay_date=datetime.date(2026, 8, 1),
            basic_salary=sal * Decimal('0.65'),
            hra=sal * Decimal('0.20'),
            special_allowance=sal * Decimal('0.15'),
            bonus=Decimal('0.00'),
            pf_deduction=Decimal('1800.00'),
            tds_deduction=Decimal('1000.00'),
            other_deduction=Decimal('0.00'),
            net_salary=(sal - Decimal('2800.00')),
            payment_mode='Bank Transfer (NEFT)',
            transaction_id='TXN-MT-202607-7412',
            status='paid'
        )
        salary_slips = SalarySlip.objects.filter(faculty=faculty).order_by('-pay_date')

    latest_salary = salary_slips.first()

    context = {
        'faculty': faculty,
        'today': today,
        'today_attendance': today_attendance,
        'present_days': present_days,
        'leave_days': leave_days,
        'half_days': half_days,
        'absent_days': absent_days,
        'attendance_percentage': attendance_percentage,
        'recent_attendances': recent_attendances,
        'salary_slips': salary_slips,
        'latest_salary': latest_salary,
    }
    return render(request, 'faculty_dashboard.html', context)


def salary_slip_view(request, slip_id):
    faculty_id = request.session.get('faculty_id')
    if not faculty_id and not (request.user.is_authenticated and request.user.is_superuser):
        messages.info(request, "Please log in to the Faculty Portal to view your salary slip.")
        return redirect('faculty_login')

    slip = get_object_or_404(SalarySlip, id=slip_id)

    # Security: If faculty is logged in, only allow viewing their own slip
    if faculty_id and slip.faculty.faculty_id != faculty_id:
        messages.error(request, "Unauthorized access to salary slip.")
        return redirect('faculty_dashboard')

    return render(request, 'salary_slip.html', {'slip': slip, 'faculty': slip.faculty})


def faculty_logout(request):
    request.session.pop('faculty_id', None)
    request.session.pop('faculty_name', None)
    messages.success(request, "You have been logged out of the Faculty Portal.")
    return redirect('faculty_login')


from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .utils import verify_recaptcha, validate_indian_phone


def _validate_popup_lead_fields(name, phone, email, lead_type, city):
    """Validate popup lead form payload; returns (error_message_or_none, clean_phone)."""
    if not name:
        return 'Please enter your full name.', None
    if len(name) < 2 or len(name) > 100:
        return 'Full name must be between 2 and 100 characters.', None
    if not re.match(r"^[a-zA-Z\s.'\-\u0900-\u097F]+$", name) or len(re.findall(r'[a-zA-Z\u0900-\u097F]', name)) < 2:
        return 'Please enter a valid full name (letters only).', None

    is_valid_phone, phone_result = validate_indian_phone(phone)
    if not is_valid_phone:
        return phone_result, None

    if email:
        if len(email) > 150:
            return 'Email address is too long.', None
        try:
            validate_email(email)
        except ValidationError:
            return 'Please enter a valid email address.', None

    valid_lead_types = {choice[0] for choice in PopUpLead.LEAD_TYPE_CHOICES}
    if lead_type not in valid_lead_types:
        return 'Invalid inquiry category selected.', None

    if city:
        if len(city) < 2 or len(city) > 100:
            return 'City / Location must be between 2 and 100 characters.', None
        if not re.match(r"^[a-zA-Z0-9\s.,'\-()&\u0900-\u097F]+$", city) or len(re.findall(r'[a-zA-Z\u0900-\u097F]', city)) < 2:
            return 'Please enter a valid city or location name.', None

    return None, phone_result


def popup_lead_submit(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        lead_type = (request.POST.get('lead_type') or 'job_seeking').strip()
        branch = request.POST.get('branch_or_stream', '').strip()[:150]
        city = request.POST.get('college_or_city', '').strip()

        error_msg, clean_phone_num = _validate_popup_lead_fields(name, phone, email, lead_type, city)
        if error_msg:
            return JsonResponse({'status': 'error', 'message': error_msg}, status=400)

        lead = PopUpLead.objects.create(
            name=name,
            phone=clean_phone_num,
            email=email,
            lead_type=lead_type,
            branch_or_stream=branch,
            college_or_city=city,
        )

        return JsonResponse({
            'status': 'success',
            'message': f"Thank you {name}! Your inquiry for {lead.get_lead_type_display()} has been registered. Our admission counselor will contact you shortly on {clean_phone_num}!"
        })

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)


def send_otp_api(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)

    client_ip = get_client_ip(request)
    email = (request.POST.get('email') or '').strip().lower()
    email_ok, email_result = validate_strict_email(email)
    if not email_ok:
        return JsonResponse({'status': 'error', 'message': email_result}, status=400)
    email = email_result

    allowed_ip, retry_ip = check_rate_limit(f"pwd_otp_ip:{client_ip}", 8, 900)
    allowed_email, retry_email = check_rate_limit(f"pwd_otp_email:{email}", 5, 900)
    if not allowed_ip or not allowed_email:
        wait_secs = max(retry_ip, retry_email)
        security_logger.warning("Password reset OTP rate limited email=%s IP=%s", email, client_ip)
        return JsonResponse({
            'status': 'error',
            'message': f'Too many OTP requests. Please wait {wait_secs} seconds before trying again.'
        }, status=429)

    student = Registration.objects.filter(email__iexact=email, is_active=True).order_by('-created_at').first()
    faculty = Faculty.objects.filter(email__iexact=email, is_active=True).first()
    if not student and not faculty:
        security_logger.info("Password reset requested for unregistered email=%s IP=%s", email, client_ip)
        return JsonResponse({
            'status': 'error',
            'message': 'No active student or faculty account found with this email address.'
        }, status=404)

    cooldown_seconds = getattr(settings, 'OTP_RESEND_COOLDOWN_SECONDS', 60)
    expiry_seconds = getattr(settings, 'OTP_EXPIRY_SECONDS', 300)
    now = timezone.now()

    latest_otp = PasswordResetOTP.objects.filter(email__iexact=email, is_used=False).first()
    if latest_otp and latest_otp.last_sent_at:
        elapsed = int((now - latest_otp.last_sent_at).total_seconds())
        if elapsed < cooldown_seconds:
            return JsonResponse({
                'status': 'error',
                'message': f'Please wait {cooldown_seconds - elapsed} seconds before requesting another OTP.'
            }, status=429)

    PasswordResetOTP.objects.filter(email__iexact=email, is_used=False).update(is_used=True)

    otp_code = generate_otp(6)
    otp_record = PasswordResetOTP(
        email=email,
        ip_address=client_ip,
        expires_at=now + timedelta(seconds=expiry_seconds),
    )
    otp_record.set_otp(otp_code, expiry_seconds=expiry_seconds)
    otp_record.save()

    recipient_name = (student.full_name if student else faculty.name)
    sent, mode, msg = send_email_otp(email, otp_code, purpose='password_reset', recipient_name=recipient_name)
    if not sent:
        otp_record.is_used = True
        otp_record.save(update_fields=['is_used'])
        return JsonResponse({'status': 'error', 'message': msg}, status=503)

    return JsonResponse({
        'status': 'success',
        'message': msg,
        'cooldown_seconds': cooldown_seconds,
        'expiry_seconds': expiry_seconds,
        'dev_console_mode': (mode == 'console'),
    })


def verify_otp_api(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)

    client_ip = get_client_ip(request)
    email = (request.POST.get('email') or '').strip().lower()
    entered_otp = (request.POST.get('otp') or '').strip()
    new_password = request.POST.get('new_password') or ''

    allowed, retry_after = check_rate_limit(f"pwd_verify_ip:{client_ip}", 15, 900)
    if not allowed:
        return JsonResponse({
            'status': 'error',
            'message': f'Too many verification attempts. Please try again in {retry_after} seconds.'
        }, status=429)

    if not email or not entered_otp:
        return JsonResponse({'status': 'error', 'message': 'Email and 6-digit OTP code are required.'}, status=400)

    otp_record = PasswordResetOTP.objects.filter(email__iexact=email, is_used=False).first()
    if not otp_record:
        return JsonResponse({'status': 'error', 'message': 'No active OTP found. Please click "Send OTP" first.'}, status=400)

    if otp_record.expires_at < timezone.now():
        otp_record.is_used = True
        otp_record.save(update_fields=['is_used'])
        return JsonResponse({'status': 'error', 'message': 'OTP has expired. Please request a new OTP.'}, status=400)

    max_attempts = getattr(settings, 'OTP_MAX_ATTEMPTS', 5)
    if otp_record.attempts >= max_attempts:
        otp_record.is_used = True
        otp_record.save(update_fields=['is_used'])
        return JsonResponse({'status': 'error', 'message': 'Maximum OTP attempts exceeded. Please request a new OTP.'}, status=400)

    if not otp_record.check_otp(entered_otp):
        otp_record.attempts += 1
        otp_record.save(update_fields=['attempts'])
        remaining = max(0, max_attempts - otp_record.attempts)
        security_logger.warning("Invalid password reset OTP attempt email=%s IP=%s", email, client_ip)
        return JsonResponse({
            'status': 'error',
            'message': f'Incorrect OTP code. {remaining} attempt(s) remaining.' if remaining > 0 else 'Maximum OTP attempts exceeded. Please request a new OTP.'
        }, status=400)

    if len(new_password) < 8 or not re.search(r'[A-Za-z]', new_password) or not re.search(r'\d', new_password):
        return JsonResponse({
            'status': 'error',
            'message': 'New password must be at least 8 characters and include at least one letter and one number.'
        }, status=400)

    with transaction.atomic():
        otp_record.is_used = True
        otp_record.save(update_fields=['is_used'])

        faculty = Faculty.objects.filter(email__iexact=email, is_active=True).first()
        if faculty:
            faculty.set_password(new_password)
            faculty.save(update_fields=['password'])

        student = Registration.objects.filter(email__iexact=email, is_active=True).order_by('-created_at').first()
        if student:
            student.set_password(new_password)
            student.is_email_verified = True
            student.save(update_fields=['password', 'is_email_verified'])

    security_logger.info("Password reset via Email OTP succeeded email=%s IP=%s", email, client_ip)
    return JsonResponse({
        'status': 'success',
        'message': 'OTP verified and your password has been reset successfully! You can now log in.'
    })

def training_brochure(request):
    """
    Serves the official Maurya Technical Industrial Training Brochure / Company Profile PDF for direct download.
    """
    pdf_path = os.path.join(settings.BASE_DIR, 'static', 'brochures', 'Maurya_Technical_Training_Brochure_2026.pdf')
    if not os.path.exists(pdf_path):
        pdf_path = os.path.join(settings.BASE_DIR, 'staticfiles', 'brochures', 'Maurya_Technical_Training_Brochure_2026.pdf')
    if not os.path.exists(pdf_path):
        pdf_path = os.path.join(settings.BASE_DIR, 'static', 'brochures', 'BTech_AIML_Data_Structures_Exam_Notes.pdf')
    if os.path.exists(pdf_path):
        # Direct download attachment by default (unless preview=1 requested)
        as_att = request.GET.get('preview') != '1'
        return FileResponse(open(pdf_path, 'rb'), content_type='application/pdf', as_attachment=as_att, filename='Maurya_Technical_Training_Brochure_2026.pdf')
    raise Http404("Maurya Technical Training Brochure not found")


def placement_brochure(request):
    """
    Serves the official Maurya Technical Placement & Corporate Recruitment Brochure 2026 PDF.
    """
    pdf_path = os.path.join(settings.BASE_DIR, 'static', 'brochures', 'Maurya_Technical_Placement_Brochure_2026.pdf')
    if not os.path.exists(pdf_path):
        pdf_path = os.path.join(settings.BASE_DIR, 'staticfiles', 'brochures', 'Maurya_Technical_Placement_Brochure_2026.pdf')
    if os.path.exists(pdf_path):
        return FileResponse(open(pdf_path, 'rb'), content_type='application/pdf', filename='Maurya_Technical_Placement_Brochure_2026.pdf')
    raise Http404("Maurya Technical Placement Brochure 2026 not found")


def btech_aiml_notes(request):
    """
    Serves the B.Tech AI & ML - Data Structures 50-Page Detailed Exam Notes PDF.
    """
    pdf_path = os.path.join(settings.BASE_DIR, 'static', 'brochures', 'BTech_AIML_Data_Structures_Exam_Notes.pdf')
    if not os.path.exists(pdf_path):
        pdf_path = os.path.join(settings.BASE_DIR, 'staticfiles', 'brochures', 'BTech_AIML_Data_Structures_Exam_Notes.pdf')
    if os.path.exists(pdf_path):
        return FileResponse(open(pdf_path, 'rb'), content_type='application/pdf', filename='BTech_AIML_Data_Structures_Exam_Notes.pdf')
    raise Http404("B.Tech AI & ML Notes not found")


def resume_builder(request):
    """
    Interactive Online Resume Builder with 4 ATS-friendly templates,
    live real-time preview, and PDF/Print export for Maurya Technical students and job seekers.
    """
    return render(request, 'resume_builder.html')


def polytechnic_news(request):
    """
    Dedicated view for Polytechnic (Diploma / BTEUP) breaking news, circulars & exam updates.
    """
    return breaking_news(request, forced_category='polytechnic')


def btech_news(request):
    """
    Dedicated view for B.Tech (AKTU / Engineering) breaking news, circulars & exam updates.
    """
    return breaking_news(request, forced_category='btech')


def breaking_news(request, forced_category=None):
    """
    Polytechnic & B.Tech Breaking News and Exam/Result Updates Page.
    Allows students to browse urgent bulletins, read bold headlines,
    see summary previews, and expand full details via 'Read More'.
    Supports dedicated Polytechnic & B.Tech views.
    """
    category_filter = (forced_category or request.GET.get('category', '')).strip().lower()

    # If no category specified or 'all', redirect directly to dedicated polytechnic news
    if not category_filter or category_filter == 'all':
        return redirect('polytechnic_news')

    search_query = request.GET.get('q', '').strip()

    news_queryset = BreakingNews.objects.filter(is_active=True)

    if category_filter in ['polytechnic', 'diploma']:
        category_filter = 'polytechnic'
        news_queryset = news_queryset.filter(
            Q(category='polytechnic') | 
            Q(title__icontains='bteup') | 
            Q(title__icontains='polytechnic') | 
            Q(title__icontains='पॉलिटेक्निक') | 
            Q(title__icontains='डिप्लोमा')
        ).exclude(category='btech')
    elif category_filter in ['btech', 'aktu', 'engineering']:
        category_filter = 'btech'
        news_queryset = news_queryset.filter(
            Q(category='btech') | 
            Q(title__icontains='aktu') | 
            Q(title__icontains='b.tech') | 
            Q(title__icontains='बी.टेक') | 
            Q(title__icontains='btech')
        ).exclude(category='polytechnic')
    else:
        news_queryset = news_queryset.filter(category=category_filter)

    if search_query:
        news_queryset = news_queryset.filter(
            Q(title__icontains=search_query) |
            Q(short_description__icontains=search_query) |
            Q(full_content__icontains=search_query) |
            Q(author_or_source__icontains=search_query)
        )

    # All news items
    news_items = news_queryset.order_by('-is_pinned', '-published_date', '-created_at')

    # Top breaking items for marquee / ticker
    breaking_tickers = news_queryset.filter(is_breaking=True).order_by('-published_date')[:8]
    if not breaking_tickers.exists():
        breaking_tickers = BreakingNews.objects.filter(is_active=True, is_breaking=True).order_by('-published_date')[:8]
    if not breaking_tickers.exists():
        breaking_tickers = news_queryset[:5]

    # Category counts for tabs
    total_count = BreakingNews.objects.filter(is_active=True).count()
    polytechnic_count = BreakingNews.objects.filter(is_active=True).filter(
        Q(category='polytechnic') | Q(title__icontains='bteup') | Q(title__icontains='polytechnic') | Q(title__icontains='पॉलिटेक्निक') | Q(title__icontains='डिप्लोमा')
    ).exclude(category='btech').distinct().count()
    btech_count = BreakingNews.objects.filter(is_active=True).filter(
        Q(category='btech') | Q(title__icontains='aktu') | Q(title__icontains='b.tech') | Q(title__icontains='बी.टेक') | Q(title__icontains='btech')
    ).exclude(category='polytechnic').distinct().count()
    exam_count = BreakingNews.objects.filter(is_active=True, category='exam_result').count()
    job_count = BreakingNews.objects.filter(is_active=True, category='job_internship').count()

    # Dynamic headings & contextual text based on mode
    if category_filter == 'polytechnic':
        page_mode = 'polytechnic'
        page_heading = 'पॉलिटेक्निक (डिप्लोमा) ब्रेकिंग न्यूज़ 2026'
        page_subheading = 'प्राविधिक शिक्षा परिषद (BTEUP लखनऊ), पॉलिटेक्निक 1st, 3rd, 5th सेमेस्टर परीक्षा टाइम-टेबल, स्क्रूटनी रिजल्ट, एडमिट कार्ड व डिप्लोमा आधिकारिक सूचनाएं।'
        active_hub = 'polytechnic'
    elif category_filter == 'btech':
        page_mode = 'btech'
        page_heading = 'बी.टेक (B.Tech) ब्रेकिंग न्यूज़ 2026'
        page_subheading = 'डॉ. एपीजे अब्दुल कलाम प्राविधिक विश्वविद्यालय (AKTU लखनऊ), बी.टेक सेमेस्टर परीक्षा, कैरी ओवर (COP), परीक्षा केंद्र सूची, ईआरपी रिजल्ट व नोटिस।'
        active_hub = 'btech'
    else:
        page_mode = 'all'
        page_heading = 'Polytechnic & B.Tech Breaking News 2026'
        page_subheading = 'प्राविधिक शिक्षा परिषद (BTEUP), डॉ. एपीजे अब्दुल कलाम प्राविधिक विश्वविद्यालय (AKTU), परीक्षा समय-सारिणी (Date Sheet), रिजल्ट्स, स्कॉलरशिप व प्लेसमेंट अपडेट्स।'
        active_hub = 'all'

    context = {
        'news_items': news_items,
        'breaking_tickers': breaking_tickers,
        'selected_category': category_filter,
        'search_query': search_query,
        'total_count': total_count,
        'polytechnic_count': polytechnic_count,
        'btech_count': btech_count,
        'exam_count': exam_count,
        'job_count': job_count,
        'page_mode': page_mode,
        'page_heading': page_heading,
        'page_subheading': page_subheading,
        'active_hub': active_hub,
    }
    return render(request, 'breaking_news.html', context)


def breaking_news_detail(request, slug):
    """
    Dedicated permalink page for individual breaking news item.
    Increments view count and provides social sharing links.
    """
    news = get_object_or_404(BreakingNews, slug=slug, is_active=True)
    
    # Increment views count
    news.views_count += 1
    news.save(update_fields=['views_count'])

    related_news = BreakingNews.objects.filter(is_active=True).exclude(pk=news.pk).filter(
        Q(category=news.category) | Q(category='all')
    ).order_by('-published_date')[:4]

    breaking_tickers = BreakingNews.objects.filter(is_active=True, is_breaking=True).order_by('-published_date')[:6]

    context = {
        'news': news,
        'related_news': related_news,
        'breaking_tickers': breaking_tickers,
    }
    return render(request, 'breaking_news_detail.html', context)


def notes_portal(request, course=None, branch=None, year=None, semester=None):
    """
    Hierarchical Notes Portal for B.Tech & Polytechnic:
    Level 1: Course Selection (B.Tech / Polytechnic)
    Level 2: Branch Selection (EE, CE, ME, CS)
    Level 3: Year Selection (Polytechnic: 1st, 2nd, 3rd | B.Tech: 1st, 2nd, 3rd, 4th)
    Level 4: Semester Selection (Year 1: Sem 1, 2 | Year 2: Sem 3, 4 | Year 3: Sem 5, 6 | Year 4: Sem 7, 8)
    Level 5: Subject Notes, Handwritten Units, PYQs & PDF Downloads.
    """
    # 1. Resolve Course
    selected_course = (course or request.GET.get('course', 'btech')).lower().strip()
    if selected_course not in COURSES_DATA:
        selected_course = 'btech'

    # 2. Resolve Branch
    selected_branch = (branch or request.GET.get('branch', 'ee')).lower().strip()
    if selected_branch not in BRANCHES_DATA:
        selected_branch = 'ee'

    # 3. Resolve Semester directly (Course -> Branch -> Semester flow)
    max_sem = COURSES_DATA[selected_course]['semesters_count']
    max_year = COURSES_DATA[selected_course]['years_count']
    raw_sem = semester or request.GET.get('semester')
    raw_year = year or request.GET.get('year')

    if raw_sem is not None:
        try:
            selected_semester = int(raw_sem)
        except (ValueError, TypeError):
            selected_semester = 1
        selected_semester = max(1, min(max_sem, selected_semester))
        selected_year = min(max_year, (selected_semester + 1) // 2)
    elif raw_year is not None:
        try:
            selected_year = int(raw_year)
        except (ValueError, TypeError):
            selected_year = 1
        selected_year = max(1, min(max_year, selected_year))
        selected_semester = (selected_year * 2) - 1
    else:
        selected_semester = 1
        selected_year = 1

    all_semesters_list = list(range(1, max_sem + 1))
    
    # Semesters grouped with year labels for clear user experience
    grouped_semesters = []
    for y in range(1, max_year + 1):
        sems = YEAR_SEMESTER_MAP[selected_course].get(y, [])
        grouped_semesters.append({
            'year': y,
            'year_name': f"{y}st Year" if y == 1 else f"{y}nd Year" if y == 2 else f"{y}rd Year" if y == 3 else f"{y}th Year",
            'hindi_year': "प्रथम वर्ष" if y == 1 else "द्वितीय वर्ष" if y == 2 else "तृतीय वर्ष" if y == 3 else "चतुर्थ वर्ष",
            'semesters': sems
        })

    # Allowed semesters for the current year
    allowed_semesters = YEAR_SEMESTER_MAP[selected_course].get(selected_year, [1, 2])

    # Search Query
    search_q = request.GET.get('q', '').strip()
    has_selection = bool(course or request.GET.get('course') or request.GET.get('branch') or request.GET.get('semester') or search_q)

    # Full catalog merged for instantaneous interactive UI
    import copy
    full_catalog = copy.deepcopy(SUBJECTS_DB)

    # Index database notes for fast lookup & enrichment
    all_db_notes = {
        (dn.subject_code or '').strip().upper(): dn
        for dn in EngineeringNote.objects.filter(is_active=True)
    }

    # Helper to ignore legacy placeholder Drive URLs and provide real external notes links
    def resolve_external_note_url(raw_url, course_key, code_val, name_val):
        url_str = (raw_url or '').strip()
        if url_str and 'MT-DRIVE-' not in url_str and '1MauryaTech_' not in url_str and '1MT_' not in url_str:
            return url_str
        return 'https://academicark.in/' if course_key == 'btech' else 'https://bteuppoint.in/'

    # Enrich full_catalog subjects with real external notes links & stats
    for c_key, c_val in full_catalog.items():
        for b_key, b_val in c_val.items():
            for sem_num, sub_list in b_val.items():
                for sub_item in sub_list:
                    code_u = (sub_item.get('code') or '').strip().upper()
                    sub_name = sub_item.get('name', '')
                    if code_u in all_db_notes:
                        dn = all_db_notes[code_u]
                        sub_item['external_url'] = resolve_external_note_url(dn.external_pdf_url, c_key, code_u, sub_name)
                        sub_item['downloads_count'] = dn.downloads_count
                        sub_item['notes_content'] = dn.description or ''
                    else:
                        sub_item['external_url'] = resolve_external_note_url('', c_key, code_u, sub_name)
                        sub_item['downloads_count'] = 350
                        sub_item['notes_content'] = ''

    # Get standard curriculum subjects
    subjects_list = get_subjects_for_selection(selected_course, selected_branch, selected_semester)

    # Fetch custom admin-uploaded database notes for this selection
    db_notes = EngineeringNote.objects.filter(
        is_active=True,
        course=selected_course,
        branch=selected_branch,
        semester=selected_semester
    )

    # Merge database notes into subjects list
    formatted_subjects = []
    seen_codes = set()

    for s in subjects_list:
        code_u = s['code'].strip().upper()
        seen_codes.add(code_u)
        item = dict(s)
        if code_u in all_db_notes:
            dn = all_db_notes[code_u]
            item['external_url'] = resolve_external_note_url(dn.external_pdf_url, selected_course, code_u, s.get('name', ''))
            item['downloads_count'] = dn.downloads_count
            item['notes_content'] = dn.description or ''
        else:
            item['external_url'] = resolve_external_note_url('', selected_course, code_u, s.get('name', ''))
            item['downloads_count'] = 350
            item['notes_content'] = ''
        formatted_subjects.append(item)

    # Prepend any custom DB notes not in standard curriculum
    for dn in db_notes:
        code_u = (dn.subject_code or '').strip().upper()
        if code_u not in seen_codes:
            units_list = [u.strip() for u in (dn.description or '').split('\n') if u.strip() and not u.startswith('===') and not u.startswith('[')]
            if not units_list:
                units_list = ['Unit 1: Fundamentals', 'Unit 2: Derivations', 'Unit 3: Numerical', 'Unit 4: Advanced', 'Unit 5: PYQ']
            formatted_subjects.insert(0, {
                'code': dn.subject_code or 'NOTE-DOC',
                'name': dn.title,
                'hindi': dn.hindi_title or '',
                'units': units_list[:5],
                'pages': dn.total_pages or 50,
                'size': dn.file_size or '15 MB',
                'pyq': dn.has_pyq,
                'handwritten': dn.is_handwritten,
                'external_url': resolve_external_note_url(dn.external_pdf_url, selected_course, code_u, dn.title),
                'downloads_count': dn.downloads_count,
                'notes_content': dn.description or '',
                'db_id': dn.pk,
                'is_sample_available': True,
            })

    # Handle Search filter if provided
    search_results = None
    if search_q:
        q_lower = search_q.lower()
        search_results = []
        # Search all semesters of current course & branch or all branches
        for b_id in BRANCHES_DATA.keys():
            b_sems = SUBJECTS_DB.get(selected_course, {}).get(b_id, {})
            for s_num, sub_items in b_sems.items():
                for sub in sub_items:
                    units_str = " ".join(sub.get('units', [])).lower()
                    if (q_lower in sub['name'].lower() or
                        q_lower in sub['code'].lower() or
                        q_lower in sub.get('hindi', '').lower() or
                        q_lower in units_str):
                        res_item = dict(sub)
                        res_item['branch_id'] = b_id
                        res_item['branch_name'] = BRANCHES_DATA[b_id]['short_name']
                        res_item['semester'] = s_num
                        res_item['year'] = (s_num + 1) // 2
                        search_results.append(res_item)

    # Years available for selected course
    years_list = list(range(1, max_year + 1))

    # Calculate overall total notes count for stats
    total_notes_count = 0
    for c in SUBJECTS_DB.values():
        for b in c.values():
            for sem_list in b.values():
                total_notes_count += len(sem_list)
    total_notes_count += EngineeringNote.objects.filter(is_active=True).count()

    # Pass the entire hierarchy structure to Javascript for rapid instant switching
    hierarchy_json = {
        'courses': COURSES_DATA,
        'branches': BRANCHES_DATA,
        'year_semesters': YEAR_SEMESTER_MAP,
        'current': {
            'course': selected_course,
            'branch': selected_branch,
            'year': selected_year,
            'semester': selected_semester
        }
    }

    context = {
        'courses_data': COURSES_DATA,
        'branches_data': BRANCHES_DATA,
        'year_semester_map': YEAR_SEMESTER_MAP,
        'selected_course': selected_course,
        'selected_branch': selected_branch,
        'selected_year': selected_year,
        'selected_semester': selected_semester,
        'current_course_info': COURSES_DATA[selected_course],
        'current_branch_info': BRANCHES_DATA[selected_branch],
        'years_list': years_list,
        'allowed_semesters': allowed_semesters,
        'all_semesters_list': all_semesters_list,
        'grouped_semesters': grouped_semesters,
        'subjects': formatted_subjects,
        'search_q': search_q,
        'search_results': search_results,
        'total_notes_count': total_notes_count,
        'has_selection': has_selection,
        'full_catalog_json_str': json.dumps(full_catalog),
        'hierarchy_json_str': json.dumps(hierarchy_json),
    }

    return render(request, 'notes.html', context)


def download_note(request, subject_code=None):
    """
    Handles PDF download for notes.
    Directly serves the official Maurya Technical Training Brochure PDF
    and forces browser file download via as_attachment=True.
    Supports ?mode=drive to download/redirect directly from Google Drive.
    """
    subject_code = (subject_code or '').strip().upper()
    mode = request.GET.get('mode', '').lower().strip()
    safe_code = re.sub(r'[^A-Za-z0-9_-]', '', subject_code)

    # 1. Drive redirect mode
    if mode == 'drive':
        db_note = EngineeringNote.objects.filter(subject_code__iexact=subject_code, is_active=True).first() if subject_code else None
        if db_note and db_note.external_pdf_url:
            from django.shortcuts import redirect
            return redirect(db_note.external_pdf_url)
        from django.shortcuts import redirect
        return redirect(f"https://drive.google.com/uc?export=download&id=1MauryaTech_{safe_code or 'Training'}_Brochure2026")

    # 2. Update DB download count if note exists
    if subject_code:
        db_note = EngineeringNote.objects.filter(subject_code__iexact=subject_code, is_active=True).first()
        if db_note:
            db_note.downloads_count += 1
            db_note.save(update_fields=['downloads_count'])

    # 3. Serve the official Training Brochure PDF (as requested: 'isme is pdf ko daa add kar do')
    brochure_path = os.path.join(settings.BASE_DIR, 'static', 'brochures', 'Maurya_Technical_Training_Brochure_2026.pdf')
    if not os.path.exists(brochure_path):
        brochure_path = os.path.join(settings.BASE_DIR, 'staticfiles', 'brochures', 'Maurya_Technical_Training_Brochure_2026.pdf')
    if not os.path.exists(brochure_path) and safe_code:
        media_pdf = os.path.join(settings.BASE_DIR, 'media', 'notes_pdfs', f"{safe_code}_Notes_MauryaTechnical.pdf")
        if os.path.exists(media_pdf):
            brochure_path = media_pdf

    if os.path.exists(brochure_path):
        filename = f"{safe_code}_Notes_MauryaTechnical.pdf" if safe_code else "Maurya_Technical_Training_Brochure_2026.pdf"
        return FileResponse(open(brochure_path, 'rb'), as_attachment=True, filename=filename, content_type='application/pdf')

    raise Http404("Notes PDF not found")


def _serialize_team_member(member):
    """Serialize a TeamMember model instance into a JSON-safe dictionary."""
    return {
        'id': member.id,
        'name': member.name,
        'role': member.role,
        'qualification': member.qualification,
        'organization': member.organization,
        'tech_stack': member.tech_stack,
        'bio': member.bio,
        'phone': member.phone,
        'email': member.email,
        'photo_url': member.photo_src,
        'display_order': member.display_order,
        'show_on_home': member.show_on_home,
        'is_active': member.is_active,
    }


def _parse_request_payload(request):
    """Extract payload from JSON body or form POST data."""
    content_type = request.content_type or ''
    if 'application/json' in content_type and request.body:
        try:
            data = json.loads(request.body.decode('utf-8'))
            return data if isinstance(data, dict) else {}
        except (ValueError, UnicodeDecodeError):
            return None
    return request.POST


def _parse_bool(val, default=True):
    if isinstance(val, bool):
        return val
    if val is None:
        return default
    return str(val).strip().lower() in ('1', 'true', 'yes', 'on')


def _require_superuser_api(request):
    if not (request.user.is_authenticated and request.user.is_superuser):
        return JsonResponse(
            {'status': 'error', 'message': 'Executive superuser authentication required.'},
            status=403
        )
    return None


def team_members_api(request):
    """
    GET: Return active team members as JSON (supports ?home_only=1 and ?role=...).
    POST: Create a new team member (authenticated superuser only).
    """
    if request.method == 'GET':
        qs = TeamMember.objects.filter(is_active=True).order_by('display_order', 'id')
        if _parse_bool(request.GET.get('home_only'), default=False):
            qs = qs.filter(show_on_home=True)
        role_filter = request.GET.get('role', '').strip()
        if role_filter:
            qs = qs.filter(role__icontains=role_filter)
        members = [_serialize_team_member(m) for m in qs]
        return JsonResponse({'status': 'success', 'count': len(members), 'team_members': members})

    if request.method == 'POST':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        name = str(payload.get('name', '')).strip()
        role = str(payload.get('role', '')).strip()
        if not name or not role:
            return JsonResponse({'status': 'error', 'message': 'Both name and role are required.'}, status=400)

        try:
            display_order = max(0, int(payload.get('display_order', 1)))
        except (TypeError, ValueError):
            return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        member = TeamMember.objects.create(
            name=name,
            role=role,
            qualification=str(payload.get('qualification', 'Diploma, B.Tech (CSE)')).strip(),
            organization=str(payload.get('organization', 'Maurya Technical Private Limited')).strip(),
            tech_stack=str(payload.get('tech_stack', '')).strip(),
            bio=str(payload.get('bio', '')).strip(),
            phone=str(payload.get('phone', '9198483820')).strip(),
            email=str(payload.get('email', 'info@mauryatechnical.com')).strip(),
            image_url=str(payload.get('image_url', '')).strip() or None,
            photo=request.FILES.get('photo'),
            display_order=display_order,
            show_on_home=_parse_bool(payload.get('show_on_home'), default=True),
            is_active=_parse_bool(payload.get('is_active'), default=True),
        )
        return JsonResponse({'status': 'success', 'team_member': _serialize_team_member(member)}, status=201)

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


def team_member_detail_api(request, member_id):
    """
    GET: Fetch a single team member by ID.
    PATCH/PUT/POST: Update team member fields (authenticated superuser only).
    DELETE: Remove a team member (authenticated superuser only).
    """
    is_admin = request.user.is_authenticated and request.user.is_superuser
    member = TeamMember.objects.filter(id=member_id).first()
    if not member or (not member.is_active and not is_admin):
        return JsonResponse({'status': 'error', 'message': 'Team member not found.'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'status': 'success', 'team_member': _serialize_team_member(member)})

    if request.method in ('PATCH', 'PUT', 'POST'):
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        text_fields = ('name', 'role', 'qualification', 'organization', 'tech_stack', 'bio', 'phone', 'email', 'image_url')
        for field in text_fields:
            if field in payload:
                val = str(payload.get(field, '')).strip()
                if field in ('name', 'role') and not val:
                    return JsonResponse({'status': 'error', 'message': f'{field} cannot be empty.'}, status=400)
                setattr(member, field, val if val or field != 'image_url' else None)

        if 'display_order' in payload:
            try:
                member.display_order = max(0, int(payload.get('display_order')))
            except (TypeError, ValueError):
                return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        for bool_field in ('show_on_home', 'is_active'):
            if bool_field in payload:
                setattr(member, bool_field, _parse_bool(payload.get(bool_field)))

        if 'photo' in request.FILES:
            member.photo = request.FILES['photo']

        member.save()
        return JsonResponse({'status': 'success', 'team_member': _serialize_team_member(member)})

    if request.method == 'DELETE':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err
        deleted_id = member.id
        member.delete()
        return JsonResponse({'status': 'success', 'deleted_id': deleted_id})

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


def _serialize_offer_letter(item):
    """Serialize an OfferLetterAchievement instance into a JSON-safe dictionary."""
    return {
        'id': item.id,
        'name': item.name,
        'technology': item.technology,
        'college_name': item.college_name,
        'photo_url': item.photo_src,
        'display_order': item.display_order,
        'show_on_home': item.show_on_home,
        'is_active': item.is_active,
        'updated_at': item.updated_at.isoformat() if item.updated_at else None,
    }


def offer_letters_api(request):
    """
    GET: Return active OfferLetterAchievement records as JSON (supports ?home_only=1, ?technology=..., ?college=...).
    POST: Create a new OfferLetterAchievement record (authenticated superuser only).
    """
    if request.method == 'GET':
        qs = OfferLetterAchievement.objects.filter(is_active=True).order_by('display_order', '-created_at', 'id')
        if _parse_bool(request.GET.get('home_only'), default=False):
            qs = qs.filter(show_on_home=True)
        tech_filter = request.GET.get('technology', '').strip()
        if tech_filter:
            qs = qs.filter(technology__icontains=tech_filter)
        college_filter = request.GET.get('college', '').strip()
        if college_filter:
            qs = qs.filter(college_name__icontains=college_filter)
        items = [_serialize_offer_letter(item) for item in qs]
        return JsonResponse({'status': 'success', 'count': len(items), 'offer_letters': items})

    if request.method == 'POST':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        name = str(payload.get('name', '')).strip()
        technology = str(payload.get('technology', '')).strip()
        if not name or not technology:
            return JsonResponse({'status': 'error', 'message': 'Both name and technology are required.'}, status=400)

        try:
            display_order = max(0, int(payload.get('display_order', 1)))
        except (TypeError, ValueError):
            return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        item = OfferLetterAchievement.objects.create(
            name=name,
            technology=technology,
            college_name=str(payload.get('college_name', '')).strip(),
            image_url=str(payload.get('image_url', '')).strip() or None,
            photo=request.FILES.get('photo'),
            display_order=display_order,
            show_on_home=_parse_bool(payload.get('show_on_home'), default=True),
            is_active=_parse_bool(payload.get('is_active'), default=True),
        )
        return JsonResponse({'status': 'success', 'offer_letter': _serialize_offer_letter(item)}, status=201)

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


def offer_letter_detail_api(request, achievement_id):
    """
    GET: Fetch a single OfferLetterAchievement record by ID.
    PATCH/PUT/POST: Update OfferLetterAchievement fields or photo (authenticated superuser only).
    DELETE: Remove OfferLetterAchievement record (authenticated superuser only).
    """
    is_admin = request.user.is_authenticated and request.user.is_superuser
    item = OfferLetterAchievement.objects.filter(id=achievement_id).first()
    if not item or (not item.is_active and not is_admin):
        return JsonResponse({'status': 'error', 'message': 'Offer letter achievement not found.'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'status': 'success', 'offer_letter': _serialize_offer_letter(item)})

    if request.method in ('PATCH', 'PUT', 'POST'):
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        for field in ('name', 'technology', 'college_name', 'image_url'):
            if field in payload:
                val = str(payload.get(field, '')).strip()
                if field in ('name', 'technology') and not val:
                    return JsonResponse({'status': 'error', 'message': f'{field} cannot be empty.'}, status=400)
                setattr(item, field, val if val or field != 'image_url' else None)

        if 'display_order' in payload:
            try:
                item.display_order = max(0, int(payload.get('display_order')))
            except (TypeError, ValueError):
                return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        for bool_field in ('show_on_home', 'is_active'):
            if bool_field in payload:
                setattr(item, bool_field, _parse_bool(payload.get(bool_field)))

        if 'photo' in request.FILES:
            item.photo = request.FILES['photo']

        item.save()
        return JsonResponse({'status': 'success', 'offer_letter': _serialize_offer_letter(item)})

    if request.method == 'DELETE':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err
        deleted_id = item.id
        item.delete()
        return JsonResponse({'status': 'success', 'deleted_id': deleted_id})

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


def _serialize_director(director):
    """Serialize a Director instance into a JSON-safe dictionary."""
    return {
        'id': director.id,
        'section_badge': director.section_badge,
        'section_heading': director.section_heading,
        'name': director.name,
        'role_badge': director.role_badge,
        'organization': director.organization,
        'short_qualification': director.short_qualification,
        'role_highlights': director.badges_list,
        'vision_quote': director.vision_quote,
        'quote_attribution': director.quote_attribution,
        'strategic_pillars': [
            {'title': p['title'], 'subtitle': p['subtitle']}
            for p in director.pillars_list
        ],
        'linkedin_url': director.linkedin_url,
        'instagram_url': director.instagram_url,
        'whatsapp_number': director.whatsapp_number,
        'whatsapp_message': director.whatsapp_message,
        'whatsapp_url': director.whatsapp_url,
        'photo_url': director.photo_src,
        'display_order': director.display_order,
        'show_on_home': director.show_on_home,
        'is_active': director.is_active,
        'updated_at': director.updated_at.isoformat() if director.updated_at else None,
    }


def _serialize_managing_director(md):
    """Serialize a ManagingDirector instance into a JSON-safe dictionary."""
    return {
        'id': md.id,
        'section_badge': md.section_badge,
        'section_heading': md.section_heading,
        'name': md.name,
        'role_badge': md.role_badge,
        'organization': md.organization,
        'role_highlights': md.badges_list,
        'short_qualification': md.short_qualification,
        'qualification': md.qualification,
        'short_experience': md.short_experience,
        'experience': md.experience,
        'vision_quote': md.vision_quote,
        'quote_attribution': md.quote_attribution,
        'whatsapp_number': md.whatsapp_number,
        'whatsapp_message': md.whatsapp_message,
        'whatsapp_url': md.whatsapp_url,
        'call_number': md.call_number,
        'photo_url': md.photo_src,
        'display_order': md.display_order,
        'show_on_home': md.show_on_home,
        'is_active': md.is_active,
        'updated_at': md.updated_at.isoformat() if md.updated_at else None,
    }


def _normalize_multiline_field(raw_val):
    if isinstance(raw_val, list):
        return '\n'.join(str(item).strip() for item in raw_val if str(item).strip())
    return str(raw_val or '').strip()


def _normalize_pillars_field(raw_val):
    if isinstance(raw_val, list):
        lines = []
        for item in raw_val:
            if isinstance(item, dict):
                title = str(item.get('title', '')).strip()
                subtitle = str(item.get('subtitle', '')).strip()
                if title or subtitle:
                    lines.append(f"{title} | {subtitle}" if subtitle else title)
            elif str(item).strip():
                lines.append(str(item).strip())
        return '\n'.join(lines)
    return str(raw_val or '').strip()


def _leadership_list_api(request, *, model, serializer, single_key, list_key, label, text_fields, preserve_empty_fields=(), list_field_normalizers=None):
    """Shared GET/POST handler for singleton-like leadership profile tables."""
    list_field_normalizers = list_field_normalizers or {}

    if request.method == 'GET':
        qs = model.objects.filter(is_active=True).order_by('display_order', 'id')
        if _parse_bool(request.GET.get('home_only'), default=False):
            qs = qs.filter(show_on_home=True)
        profiles = [serializer(obj) for obj in qs]
        return JsonResponse({
            'status': 'success',
            'count': len(profiles),
            single_key: profiles[0] if profiles else None,
            list_key: profiles,
        })

    if request.method == 'POST':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        name = str(payload.get('name', '')).strip()
        if not name:
            return JsonResponse({'status': 'error', 'message': f'{label} name is required.'}, status=400)

        try:
            display_order = max(0, int(payload.get('display_order', 1)))
        except (TypeError, ValueError):
            return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        meta = model._meta
        kwargs = {
            'name': name,
            'photo': request.FILES.get('photo'),
            'display_order': display_order,
            'show_on_home': _parse_bool(payload.get('show_on_home'), default=True),
            'is_active': _parse_bool(payload.get('is_active'), default=True),
        }
        for field in text_fields:
            if field == 'name':
                continue
            default_val = meta.get_field(field).default
            if field in preserve_empty_fields:
                kwargs[field] = str(payload.get(field) if field in payload else default_val).strip()
            else:
                kwargs[field] = str(payload.get(field) or default_val).strip()

        for field, normalizer in list_field_normalizers.items():
            kwargs[field] = normalizer(payload.get(field)) if field in payload else meta.get_field(field).default

        obj = model.objects.create(**kwargs)
        return JsonResponse({'status': 'success', single_key: serializer(obj)}, status=201)

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


def _leadership_detail_api(request, obj_id, *, model, serializer, single_key, label, text_fields, list_field_normalizers=None):
    """Shared GET/PATCH/PUT/POST/DELETE handler for a leadership profile record."""
    list_field_normalizers = list_field_normalizers or {}
    is_admin = request.user.is_authenticated and request.user.is_superuser
    obj = model.objects.filter(id=obj_id).first()
    if not obj or (not obj.is_active and not is_admin):
        return JsonResponse({'status': 'error', 'message': f'{label} record not found.'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'status': 'success', single_key: serializer(obj)})

    if request.method in ('PATCH', 'PUT', 'POST'):
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        for field in text_fields:
            if field in payload:
                val = str(payload.get(field, '')).strip()
                if field == 'name' and not val:
                    return JsonResponse({'status': 'error', 'message': 'name cannot be empty.'}, status=400)
                setattr(obj, field, val if val or field != 'image_url' else None)

        for field, normalizer in list_field_normalizers.items():
            if field in payload:
                setattr(obj, field, normalizer(payload.get(field)))

        if 'display_order' in payload:
            try:
                obj.display_order = max(0, int(payload.get('display_order')))
            except (TypeError, ValueError):
                return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        for bool_field in ('show_on_home', 'is_active'):
            if bool_field in payload:
                setattr(obj, bool_field, _parse_bool(payload.get(bool_field)))

        if 'photo' in request.FILES:
            obj.photo = request.FILES['photo']

        obj.save()
        return JsonResponse({'status': 'success', single_key: serializer(obj)})

    if request.method == 'DELETE':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err
        deleted_id = obj.id
        obj.delete()
        return JsonResponse({'status': 'success', 'deleted_id': deleted_id})

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


_DIRECTOR_TEXT_FIELDS = (
    'section_badge', 'section_heading', 'name', 'role_badge', 'organization',
    'short_qualification', 'vision_quote', 'quote_attribution',
    'linkedin_url', 'instagram_url', 'whatsapp_number', 'whatsapp_message', 'image_url'
)
_DIRECTOR_LIST_FIELDS = {
    'role_highlights': _normalize_multiline_field,
    'strategic_pillars': _normalize_pillars_field,
}

_MD_TEXT_FIELDS = (
    'section_badge', 'section_heading', 'name', 'role_badge', 'organization',
    'short_qualification', 'qualification', 'short_experience', 'experience',
    'vision_quote', 'quote_attribution', 'whatsapp_number', 'whatsapp_message',
    'call_number', 'image_url'
)
_MD_LIST_FIELDS = {
    'role_highlights': _normalize_multiline_field,
}


def director_api(request):
    """
    GET: Return active Director profiles as JSON (supports ?home_only=1).
    POST: Create a new Director profile (authenticated superuser only).
    """
    return _leadership_list_api(
        request,
        model=Director,
        serializer=_serialize_director,
        single_key='director',
        list_key='directors',
        label='Director',
        text_fields=_DIRECTOR_TEXT_FIELDS,
        preserve_empty_fields=('quote_attribution', 'linkedin_url', 'instagram_url', 'whatsapp_message'),
        list_field_normalizers=_DIRECTOR_LIST_FIELDS,
    )


def director_detail_api(request, director_id):
    """
    GET: Fetch a single Director record by ID.
    PATCH/PUT/POST: Update Director fields or photo (authenticated superuser only).
    DELETE: Remove Director record (authenticated superuser only).
    """
    return _leadership_detail_api(
        request,
        director_id,
        model=Director,
        serializer=_serialize_director,
        single_key='director',
        label='Director',
        text_fields=_DIRECTOR_TEXT_FIELDS,
        list_field_normalizers=_DIRECTOR_LIST_FIELDS,
    )


def managing_director_api(request):
    """
    GET: Return active Managing Director profiles as JSON (supports ?home_only=1).
    POST: Create a new Managing Director profile (authenticated superuser only).
    """
    return _leadership_list_api(
        request,
        model=ManagingDirector,
        serializer=_serialize_managing_director,
        single_key='managing_director',
        list_key='managing_directors',
        label='Managing Director',
        text_fields=_MD_TEXT_FIELDS,
        preserve_empty_fields=('quote_attribution', 'whatsapp_message'),
        list_field_normalizers=_MD_LIST_FIELDS,
    )


def managing_director_detail_api(request, md_id):
    """
    GET: Fetch a single Managing Director record by ID.
    PATCH/PUT/POST: Update MD fields or photo (authenticated superuser only).
    DELETE: Remove MD record (authenticated superuser only).
    """
    return _leadership_detail_api(
        request,
        md_id,
        model=ManagingDirector,
        serializer=_serialize_managing_director,
        single_key='managing_director',
        label='Managing Director',
        text_fields=_MD_TEXT_FIELDS,
        list_field_normalizers=_MD_LIST_FIELDS,
    )


def robots_txt(request):
    base_url = f"{request.scheme}://{request.get_host()}"
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /student/",
        "Disallow: /faculty/",
        "Disallow: /api/",
        f"Sitemap: {base_url}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    from xml.sax.saxutils import escape
    base_url = f"{request.scheme}://{request.get_host()}"
    static_paths = [
        ("/", "1.0", "daily"),
        ("/about/", "0.8", "monthly"),
        ("/trainings/", "0.9", "weekly"),
        ("/fees/", "0.9", "weekly"),
        ("/admissions/", "0.9", "weekly"),
        ("/jobs-for-freshers/", "0.8", "weekly"),
        ("/placements/", "0.9", "weekly"),
        ("/offer-letters/", "0.9", "weekly"),
        ("/job-fair/", "0.8", "monthly"),
        ("/gallery/", "0.8", "monthly"),
        ("/notes/", "0.9", "weekly"),
        ("/resume-builder/", "0.9", "weekly"),
        ("/test/", "0.9", "weekly"),
        ("/polytechnic-news/", "0.9", "daily"),
        ("/btech-news/", "0.9", "daily"),
        ("/blogs/", "0.8", "weekly"),
        ("/services/", "0.8", "monthly"),
        ("/verify-certificate/", "0.7", "monthly"),
        ("/registration/", "0.9", "weekly"),
        ("/contact/", "0.8", "monthly"),
    ]
    urls_xml = []
    for path, prio, freq in static_paths:
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{escape(base_url + path)}</loc>\n"
            f"    <changefreq>{freq}</changefreq>\n"
            f"    <priority>{prio}</priority>\n"
            f"  </url>"
        )
    for course in TrainingCourse.objects.filter(is_active=True).only('slug', 'created_at'):
        lastmod = course.created_at.strftime('%Y-%m-%d') if course.created_at else ''
        lastmod_tag = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod else ""
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{escape(f'{base_url}/trainings/{course.slug}/')}</loc>{lastmod_tag}\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>0.8</priority>\n"
            f"  </url>"
        )
    for post in BlogPost.objects.all().only('slug', 'created_at'):
        lastmod = post.created_at.strftime('%Y-%m-%d') if post.created_at else ''
        lastmod_tag = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod else ""
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{escape(f'{base_url}/blogs/{post.slug}/')}</loc>{lastmod_tag}\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>0.7</priority>\n"
            f"  </url>"
        )
    for news in BreakingNews.objects.filter(is_active=True).only('slug', 'updated_at')[:50]:
        lastmod = news.updated_at.strftime('%Y-%m-%d') if news.updated_at else ''
        lastmod_tag = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod else ""
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{escape(f'{base_url}/breaking-news/{news.slug}/')}</loc>{lastmod_tag}\n"
            f"    <changefreq>weekly</changefreq>\n"
            f"    <priority>0.7</priority>\n"
            f"  </url>"
        )

    xml_content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls_xml)
        + "\n</urlset>\n"
    )
    return HttpResponse(xml_content, content_type="application/xml; charset=utf-8")


# =====================================================================
# ONLINE EXAMINATION / TEST PORTAL VIEWS & SECURE BACKEND APIs
# =====================================================================

def _get_active_student_profile(request):
    """Return the StudentProfile stored in session if valid."""
    profile_id = request.session.get('skill_test_profile_id')
    if not profile_id:
        return None
    profile = StudentProfile.objects.filter(id=profile_id).first()
    if not profile:
        request.session.pop('skill_test_profile_id', None)
    return profile


def _get_authenticated_test_taker(request):
    """
    Resolve the currently authenticated student (Registration session),
    authenticated Django user, or verified Skill Test StudentProfile in session.
    Returns None for anonymous visitors who have not registered or submitted Student Information.
    """
    student_profile = _get_active_student_profile(request)

    student_id = request.session.get('student_id')
    if student_id:
        student = Registration.objects.filter(
            id=student_id, is_active=True, is_email_verified=True
        ).first()
        if student:
            return {
                'student': student,
                'user': None,
                'student_profile': student_profile,
                'name': student_profile.full_name if student_profile else student.full_name,
                'email': (student_profile.email if student_profile else student.email) or '',
                'role': 'student',
            }
        request.session.pop('student_id', None)
        request.session.pop('student_name', None)

    if getattr(request, 'user', None) and request.user.is_authenticated and request.user.is_active:
        full_name = (request.user.get_full_name() or '').strip() or request.user.username
        return {
            'student': None,
            'user': request.user,
            'student_profile': student_profile,
            'name': student_profile.full_name if student_profile else full_name,
            'email': (student_profile.email if student_profile else request.user.email) or '',
            'role': 'user',
        }

    if student_profile is not None:
        return {
            'student': student_profile.registration,
            'user': None,
            'student_profile': student_profile,
            'name': student_profile.full_name,
            'email': student_profile.email or '',
            'role': 'profile',
        }

    return None


def _taker_filter_q(taker):
    q = Q()
    has_clause = False
    if taker.get('student') is not None:
        q |= Q(student=taker['student'])
        has_clause = True
    if taker.get('user') is not None:
        q |= Q(user=taker['user'])
        has_clause = True
    if taker.get('student_profile') is not None:
        q |= Q(student_profile=taker['student_profile'])
        has_clause = True
    return q if has_clause else Q(pk__isnull=True)


def _attempt_belongs_to_taker(attempt, taker):
    if not taker or not attempt:
        return False
    if taker.get('student') is not None and attempt.student_id == taker['student'].id:
        return True
    if taker.get('user') is not None and attempt.user_id == taker['user'].id:
        return True
    if taker.get('student_profile') is not None and attempt.student_profile_id == taker['student_profile'].id:
        return True
    return False


def _parse_json_body(request):
    try:
        raw = request.body.decode('utf-8') if request.body else '{}'
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None


def _serialize_question_for_student(question, saved_answer=None):
    """
    Serialize a question for an active test session.
    NEVER exposes is_correct, expected_answer, or explanation.
    """
    options_list = []
    if question.question_type in ('mcq', 'true_false'):
        options_list = [
            {
                'id': opt.id,
                'option_text': opt.option_text,
            }
            for opt in question.options.all()
        ]

    image_url = ''
    if getattr(question, 'question_image', None):
        try:
            image_url = question.question_image.url
        except Exception:
            image_url = ''

    return {
        'id': question.id,
        'order': question.order,
        'subject_name': question.subject.name if question.subject_id else '',
        'subject_icon': question.subject.icon_class if question.subject_id else 'fas fa-code',
        'subject_color': question.subject.badge_color if question.subject_id else '#A81B1B',
        'question_type': question.question_type,
        'question_type_label': question.get_question_type_display(),
        'question_text': question.question_text,
        'question_image_url': image_url,
        'code_snippet': question.code_snippet or '',
        'marks': float(question.marks),
        'options': options_list,
        'saved_option_id': saved_answer.selected_option_id if saved_answer else None,
        'saved_text_answer': saved_answer.text_answer if saved_answer else '',
    }


def _get_ordered_questions_for_attempt(attempt):
    """Return active questions ordered according to attempt.question_order."""
    qs = Question.objects.filter(
        test=attempt.test, is_active=True
    ).select_related('subject').prefetch_related('options')
    q_map = {q.id: q for q in qs}

    ordered = []
    seen = set()
    for q_id in (attempt.question_order or []):
        if q_id in q_map and q_id not in seen:
            ordered.append(q_map[q_id])
            seen.add(q_id)
    for q in qs:
        if q.id not in seen:
            ordered.append(q)
            seen.add(q.id)
    return ordered


def _upsert_attempt_answers(attempt, answers_payload, ordered_questions):
    """Validate and persist student answer selections without revealing correctness."""
    if not isinstance(answers_payload, dict):
        return
    q_map = {str(q.id): q for q in ordered_questions}
    option_lookup = {}
    for q in ordered_questions:
        option_lookup[q.id] = {opt.id: opt for opt in q.options.all()}

    for raw_qid, item in answers_payload.items():
        q = q_map.get(str(raw_qid))
        if not q or not isinstance(item, dict):
            continue

        if q.question_type in ('mcq', 'true_false'):
            raw_opt_id = item.get('selected_option_id')
            selected_opt = None
            if raw_opt_id not in (None, ''):
                try:
                    opt_id_int = int(raw_opt_id)
                    selected_opt = option_lookup.get(q.id, {}).get(opt_id_int)
                except (TypeError, ValueError):
                    selected_opt = None
            is_attempted = selected_opt is not None
            StudentAnswer.objects.update_or_create(
                attempt=attempt,
                question=q,
                defaults={
                    'selected_option': selected_opt,
                    'text_answer': '',
                    'is_attempted': is_attempted,
                },
            )
        else:
            raw_text = item.get('text_answer')
            text_val = raw_text if isinstance(raw_text, str) else ''
            is_attempted = bool(text_val.strip())
            StudentAnswer.objects.update_or_create(
                attempt=attempt,
                question=q,
                defaults={
                    'selected_option': None,
                    'text_answer': text_val,
                    'is_attempted': is_attempted,
                },
            )


def _grade_and_create_result(attempt, status='submitted', submitted_at=None):
    """
    Server-side grading of a locked TestAttempt.
    Creates and returns the TestResult row.
    """
    existing_result = TestResult.objects.filter(attempt=attempt).first()
    if existing_result:
        return existing_result

    now = submitted_at or timezone.now()
    ordered_questions = _get_ordered_questions_for_attempt(attempt)
    answers_map = {
        sa.question_id: sa
        for sa in StudentAnswer.objects.filter(attempt=attempt).select_related('selected_option')
    }

    total_questions = len(ordered_questions)
    correct_answers = 0
    wrong_answers = 0
    unattempted_questions = 0
    total_marks = Decimal('0.00')
    obtained_marks = Decimal('0.00')
    negative_marks_deducted = Decimal('0.00')

    for q in ordered_questions:
        total_marks += q.marks
        sa = answers_map.get(q.id)

        if q.question_type in ('mcq', 'true_false'):
            attempted = bool(sa and sa.selected_option_id is not None and sa.selected_option.question_id == q.id)
        else:
            attempted = bool(sa and (sa.text_answer or '').strip() != '')

        if not attempted:
            unattempted_questions += 1
            if sa:
                sa.is_attempted = False
                sa.is_correct = False
                sa.marks_awarded = Decimal('0.00')
                sa.save(update_fields=['is_attempted', 'is_correct', 'marks_awarded'])
            continue

        if q.question_type in ('mcq', 'true_false'):
            is_correct = bool(sa.selected_option and sa.selected_option.is_correct)
        else:
            is_correct = q.evaluate_text_answer(sa.text_answer)

        if is_correct:
            correct_answers += 1
            marks_awarded = q.marks
            obtained_marks += q.marks
        else:
            wrong_answers += 1
            neg = q.get_effective_negative_marks()
            marks_awarded = -neg
            obtained_marks -= neg
            negative_marks_deducted += neg

        sa.is_attempted = True
        sa.is_correct = is_correct
        sa.marks_awarded = marks_awarded
        sa.save(update_fields=['is_attempted', 'is_correct', 'marks_awarded'])

    if total_marks > Decimal('0.00'):
        percentage = ((obtained_marks / total_marks) * Decimal('100')).quantize(Decimal('0.01'))
    else:
        percentage = Decimal('0.00')

    passed = percentage >= (attempt.test.passing_percentage or Decimal('0.00'))
    max_duration_secs = attempt.test.duration_minutes * 60
    elapsed_secs = max(0, min(max_duration_secs, int((now - attempt.started_at).total_seconds())))

    attempt.status = status
    attempt.submitted_at = now
    attempt.save(update_fields=['status', 'submitted_at'])

    result = TestResult.objects.create(
        attempt=attempt,
        test=attempt.test,
        student_profile=attempt.student_profile,
        student=attempt.student,
        user=attempt.user,
        student_name=attempt.student_name,
        student_email=attempt.student_email,
        total_questions=total_questions,
        correct_answers=correct_answers,
        wrong_answers=wrong_answers,
        unattempted_questions=unattempted_questions,
        total_marks=total_marks.quantize(Decimal('0.01')),
        obtained_marks=obtained_marks.quantize(Decimal('0.01')),
        negative_marks_deducted=negative_marks_deducted.quantize(Decimal('0.01')),
        percentage=percentage,
        passed=passed,
        time_taken_seconds=elapsed_secs,
    )

    if passed:
        prof = attempt.student_profile
        reg = attempt.student
        SkillTestCertificate.objects.get_or_create(
            result=result,
            defaults={
                'student_profile': prof,
                'test': attempt.test,
                'student_name': (prof.full_name if prof else attempt.student_name),
                'father_name': (prof.father_name if prof else (reg.father_name if reg and reg.father_name else '')),
                'college_name': (prof.college_name if prof else (reg.college if reg and reg.college else '')),
                'university_name': (prof.university_name if prof else ''),
                'course_branch': (prof.course_branch if prof else (reg.branch if reg and reg.branch else '')),
                'test_name': attempt.test.title,
                'obtained_marks': result.obtained_marks,
                'total_marks': result.total_marks,
                'obtained_percentage': result.percentage,
                'result_status': 'PASS',
                'issue_date': timezone.localdate(),
                'is_valid': True,
            },
        )

    return result


def _serialize_test_result(result, include_review=False):
    """Serialize a completed TestResult (and optional post-submission review & eligible certificate)."""
    cert_payload = None
    if result.passed:
        cert = SkillTestCertificate.objects.filter(result=result, is_valid=True).first()
        if cert:
            cert_payload = {
                'certificate_id': cert.certificate_id,
                'student_name': cert.student_name,
                'father_name': cert.father_name,
                'college_name': cert.college_name,
                'university_name': cert.university_name,
                'course_branch': cert.course_branch,
                'test_name': cert.test_name,
                'obtained_percentage': float(cert.obtained_percentage),
                'result_status': cert.result_status,
                'issue_date': cert.issue_date.strftime('%d %b %Y'),
                'pdf_url': reverse('skill_certificate_pdf', args=[cert.certificate_id]) + '?action=download',
                'preview_url': reverse('skill_certificate_pdf', args=[cert.certificate_id]) + '?action=inline',
                'verify_url': reverse('verify_skill_certificate_direct', args=[cert.certificate_id]),
            }

    payload = {
        'attempt_token': str(result.attempt.attempt_token),
        'attempt_status': result.attempt.status,
        'student_name': result.student_name,
        'test_id': result.test_id,
        'test_name': result.test.title,
        'category_name': result.test.category.name,
        'total_questions': result.total_questions,
        'correct_answers': result.correct_answers,
        'wrong_answers': result.wrong_answers,
        'unattempted_questions': result.unattempted_questions,
        'total_marks': float(result.total_marks),
        'obtained_marks': float(result.obtained_marks),
        'negative_marks_deducted': float(result.negative_marks_deducted),
        'percentage': float(result.percentage),
        'passing_percentage': float(result.test.passing_percentage),
        'passed': result.passed,
        'status_label': result.status_label,
        'time_taken_seconds': result.time_taken_seconds,
        'submitted_at': timezone.localtime(result.created_at).strftime('%d %b %Y, %I:%M %p'),
        'show_result_details': bool(include_review),
        'certificate': cert_payload,
        'review': [],
    }

    if include_review and result.attempt.status in ('submitted', 'expired'):
        ordered_questions = _get_ordered_questions_for_attempt(result.attempt)
        answers_map = {
            sa.question_id: sa
            for sa in StudentAnswer.objects.filter(attempt=result.attempt).select_related('selected_option')
        }
        review_items = []
        for idx, q in enumerate(ordered_questions, start=1):
            sa = answers_map.get(q.id)
            if q.question_type in ('mcq', 'true_false'):
                correct_texts = [opt.option_text for opt in q.options.all() if opt.is_correct]
                correct_answer_display = ', '.join(correct_texts)
                student_answer_display = sa.selected_option.option_text if (sa and sa.selected_option) else ''
            else:
                correct_answer_display = q.expected_answer or ', '.join(
                    opt.option_text for opt in q.options.all() if opt.is_correct
                )
                student_answer_display = sa.text_answer if sa else ''

            review_items.append({
                'number': idx,
                'subject_name': q.subject.name if q.subject_id else '',
                'question_text': q.question_text,
                'question_type': q.question_type,
                'marks': float(q.marks),
                'is_attempted': bool(sa and sa.is_attempted),
                'is_correct': bool(sa and sa.is_correct),
                'marks_awarded': float(sa.marks_awarded) if sa else 0.0,
                'student_answer': student_answer_display,
                'correct_answer': correct_answer_display,
                'explanation': q.explanation or '',
            })
        payload['review'] = review_items

    return payload


@ensure_csrf_cookie
def test_portal(request):
    """
    Single integrated Examination / TEST Portal page.
    Displays dynamic categories & subjects, published test cards,
    Student Information Form, pre-test instructions, live test runner,
    post-submission result, and verified PDF certificate download inside the same page.
    """
    selected_category = request.GET.get('category', '').strip().lower()
    selected_subject = request.GET.get('subject', '').strip().lower()
    search_query = request.GET.get('q', '').strip()
    preselect_test_id = request.GET.get('start', '').strip()

    categories = list(
        TestCategory.objects.filter(is_active=True)
        .annotate(
            active_tests_count=Count(
                'tests',
                filter=Q(tests__is_published=True, tests__is_active=True),
            )
        )
        .order_by('display_order', 'name')
    )

    subjects = list(
        TestSubject.objects.filter(is_active=True)
        .order_by('display_order', 'name')
    )

    tests_qs = (
        Test.objects.filter(is_published=True, is_active=True, category__is_active=True)
        .select_related('category')
        .prefetch_related('subjects')
        .annotate(
            annotated_total_questions=Count('questions', filter=Q(questions__is_active=True)),
            annotated_total_marks=Coalesce(
                Sum('questions__marks', filter=Q(questions__is_active=True)),
                Decimal('0.00'),
            ),
        )
        .order_by('display_order', '-created_at')
    )

    if selected_category and selected_category != 'all':
        tests_qs = tests_qs.filter(category__slug=selected_category)

    if selected_subject and selected_subject != 'all':
        tests_qs = tests_qs.filter(
            Q(subjects__slug=selected_subject) | Q(questions__subject__slug=selected_subject, questions__is_active=True)
        ).distinct()

    if search_query:
        tests_qs = tests_qs.filter(
            Q(title__icontains=search_query)
            | Q(short_description__icontains=search_query)
            | Q(eligibility__icontains=search_query)
            | Q(category__name__icontains=search_query)
            | Q(subjects__name__icontains=search_query)
        ).distinct()

    tests_list = list(tests_qs)
    taker = _get_authenticated_test_taker(request)
    student_profile = _get_active_student_profile(request)

    # Pre-fill Student Information Form from active StudentProfile or logged-in Registration
    reg_student = taker['student'] if (taker and taker.get('student')) else None
    prefill_profile = {
        'full_name': (student_profile.full_name if student_profile else (reg_student.full_name if reg_student else '')),
        'father_name': (student_profile.father_name if student_profile else (reg_student.father_name or '' if reg_student else '')),
        'college_name': (student_profile.college_name if student_profile else (reg_student.college or '' if reg_student else '')),
        'university_name': (student_profile.university_name if student_profile else ''),
        'course_branch': (student_profile.course_branch if student_profile else (reg_student.branch or '' if reg_student else '')),
        'year_semester': (student_profile.year_semester if student_profile else (reg_student.year_of_study or '' if reg_student else '')),
        'email': (student_profile.email if student_profile else (reg_student.email if reg_student else '')),
        'mobile_number': (student_profile.mobile_number if student_profile else (reg_student.phone or '' if reg_student else '')),
    }

    latest_results_by_test = {}
    in_progress_by_test = {}
    recent_results = []

    if taker:
        taker_q = _taker_filter_q(taker)
        for res in (
            TestResult.objects.filter(taker_q)
            .select_related('test', 'test__category', 'attempt')
            .order_by('-created_at')[:30]
        ):
            recent_results.append(res)
            if res.test_id not in latest_results_by_test:
                latest_results_by_test[res.test_id] = res

        now = timezone.now()
        for att in (
            TestAttempt.objects.filter(taker_q, status='in_progress', expires_at__gt=now)
            .order_by('-started_at')
        ):
            if att.test_id not in in_progress_by_test:
                in_progress_by_test[att.test_id] = att

    # Attach non-sensitive metadata for cards & pre-test instructions modal/view
    tests_meta_map = {}
    for t in tests_list:
        t.latest_result = latest_results_by_test.get(t.id)
        t.active_attempt = in_progress_by_test.get(t.id)
        subj_list = [
            {'name': s.name, 'slug': s.slug, 'icon_class': s.icon_class, 'badge_color': s.badge_color}
            for s in t.subjects.filter(is_active=True)
        ]
        tests_meta_map[str(t.id)] = {
            'id': t.id,
            'slug': t.slug,
            'title': t.title,
            'category_name': t.category.name,
            'category_icon': t.category.icon_class or 'fas fa-laptop-code',
            'subjects': subj_list,
            'short_description': t.short_description,
            'instructions': t.instructions_list,
            'eligibility': t.eligibility,
            'duration_minutes': t.duration_minutes,
            'total_questions': t.total_questions_count,
            'total_marks': float(t.total_marks_value),
            'passing_percentage': float(t.passing_percentage),
            'enable_negative_marking': t.enable_negative_marking,
            'negative_marks_per_wrong': float(t.negative_marks_per_wrong),
            'allow_multiple_attempts': t.allow_multiple_attempts,
            'has_active_attempt': bool(t.active_attempt),
            'latest_result_token': str(t.latest_result.attempt.attempt_token) if t.latest_result else '',
        }

    total_published_tests = Test.objects.filter(
        is_published=True, is_active=True, category__is_active=True
    ).count()

    context = {
        'categories': categories,
        'subjects': subjects,
        'tests': tests_list,
        'total_published_tests': total_published_tests,
        'selected_category': selected_category,
        'selected_subject': selected_subject,
        'search_query': search_query,
        'preselect_test_id': preselect_test_id if preselect_test_id.isdigit() else '',
        'taker': taker,
        'student_profile': student_profile,
        'prefill_profile': prefill_profile,
        'recent_results': recent_results[:6],
        'tests_meta': tests_meta_map,
        'login_next_url': f"{reverse('student_login')}?next={reverse('test_portal')}",
    }
    return render(request, 'test_portal.html', context)


def test_student_info_api(request):
    """
    Validate and persist the 8-field Student Information Form before starting a test.
    Saves StudentProfile in the database and binds it to the current session.
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

    full_name = (data.get('full_name') or '').strip()
    father_name = (data.get('father_name') or '').strip()
    college_name = (data.get('college_name') or '').strip()
    university_name = (data.get('university_name') or '').strip()[:250]
    course_branch = (data.get('course_branch') or '').strip()
    year_semester = (data.get('year_semester') or '').strip()
    raw_email = (data.get('email') or '').strip()
    raw_mobile = (data.get('mobile_number') or '').strip()

    errors = {}
    name_regex = r"^[a-zA-Z\s.'\-\u0900-\u097F]+$"

    if len(full_name) < 2 or len(full_name) > 150 or not re.match(name_regex, full_name) or len(re.findall(r'[a-zA-Z\u0900-\u097F]', full_name)) < 2:
        errors['full_name'] = 'Please enter a valid Full Name (letters only, at least 2 characters).'

    if len(father_name) < 2 or len(father_name) > 150 or not re.match(name_regex, father_name) or len(re.findall(r'[a-zA-Z\u0900-\u097F]', father_name)) < 2:
        errors['father_name'] = "Please enter a valid Father's Name (letters only, at least 2 characters)."

    if len(college_name) < 2 or len(college_name) > 250:
        errors['college_name'] = 'Please enter your College Name.'

    if len(course_branch) < 2 or len(course_branch) > 150:
        errors['course_branch'] = 'Please enter your Course / Branch (e.g. B.Tech CSE, Polytechnic).'

    if not year_semester or len(year_semester) > 80:
        errors['year_semester'] = 'Please enter your Year / Semester.'

    email_ok, email_result = validate_strict_email(raw_email)
    if not email_ok:
        errors['email'] = email_result

    phone_ok, phone_result = validate_indian_phone(raw_mobile)
    if not phone_ok:
        errors['mobile_number'] = phone_result

    if errors:
        first_msg = next(iter(errors.values()))
        return JsonResponse({
            'status': 'error',
            'message': first_msg,
            'errors': errors,
        }, status=400)

    if not request.session.session_key:
        request.session.create()

    reg_student = None
    sid = request.session.get('student_id')
    if sid:
        reg_student = Registration.objects.filter(id=sid, is_active=True, is_email_verified=True).first()

    existing_profile = _get_active_student_profile(request)
    if existing_profile:
        existing_profile.registration = reg_student or existing_profile.registration
        existing_profile.full_name = full_name
        existing_profile.father_name = father_name
        existing_profile.college_name = college_name
        existing_profile.university_name = university_name
        existing_profile.course_branch = course_branch
        existing_profile.year_semester = year_semester
        existing_profile.email = email_result
        existing_profile.mobile_number = phone_result
        existing_profile.session_key = request.session.session_key or ''
        existing_profile.ip_address = get_client_ip(request)
        existing_profile.save()
        profile = existing_profile
    else:
        profile = StudentProfile.objects.create(
            registration=reg_student,
            full_name=full_name,
            father_name=father_name,
            college_name=college_name,
            university_name=university_name,
            course_branch=course_branch,
            year_semester=year_semester,
            email=email_result,
            mobile_number=phone_result,
            session_key=request.session.session_key or '',
            ip_address=get_client_ip(request),
        )

    request.session['skill_test_profile_id'] = profile.id

    return JsonResponse({
        'status': 'success',
        'message': 'Student information saved successfully.',
        'profile': {
            'id': profile.id,
            'full_name': profile.full_name,
            'father_name': profile.father_name,
            'college_name': profile.college_name,
            'university_name': profile.university_name,
            'course_branch': profile.course_branch,
            'year_semester': profile.year_semester,
            'email': profile.email,
            'mobile_number': profile.mobile_number,
        },
    })


def test_start_api(request):
    """
    Start or resume a timed TestAttempt for an authenticated student/user.
    Returns ordered questions WITHOUT any correct answers or explanations.
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    taker = _get_authenticated_test_taker(request)
    if not taker:
        return JsonResponse({
            'status': 'error',
            'code': 'auth_required',
            'message': 'Please log in with your Student account to start the test.',
            'login_url': f"{reverse('student_login')}?next={reverse('test_portal')}",
            'register_url': reverse('registration'),
        }, status=401)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

    test_id = data.get('test_id')
    if not test_id:
        return JsonResponse({'status': 'error', 'message': 'Test ID is required.'}, status=400)

    test = Test.objects.select_related('category').filter(
        id=test_id, is_published=True, is_active=True, category__is_active=True
    ).first()
    if not test:
        return JsonResponse({'status': 'error', 'message': 'Selected test is unavailable or unpublished.'}, status=404)

    active_questions = list(
        Question.objects.filter(test=test, is_active=True)
        .select_related('subject')
        .prefetch_related('options')
        .order_by('order', 'id')
    )
    if not active_questions:
        return JsonResponse({'status': 'error', 'message': 'This test currently has no active questions.'}, status=400)

    taker_q = _taker_filter_q(taker)
    now = timezone.now()

    with transaction.atomic():
        # Finalize any expired in-progress attempts for this test & user
        expired_attempts = TestAttempt.objects.select_for_update().filter(
            taker_q, test=test, status='in_progress', expires_at__lte=now
        )
        for exp_att in expired_attempts:
            _grade_and_create_result(exp_att, status='expired', submitted_at=exp_att.expires_at)

        # Resume active in-progress attempt if still within duration
        active_attempt = (
            TestAttempt.objects.select_for_update()
            .filter(taker_q, test=test, status='in_progress', expires_at__gt=now)
            .order_by('-started_at')
            .first()
        )

        if not active_attempt:
            if not test.allow_multiple_attempts:
                existing_result = (
                    TestResult.objects.filter(taker_q, test=test)
                    .select_related('attempt')
                    .order_by('-created_at')
                    .first()
                )
                if existing_result:
                    return JsonResponse({
                        'status': 'error',
                        'code': 'already_attempted',
                        'message': 'You have already completed this test. Viewing your recorded result.',
                        'result_token': str(existing_result.attempt.attempt_token),
                    }, status=409)

            q_ids = [q.id for q in active_questions]
            if test.shuffle_questions:
                random.shuffle(q_ids)

            active_attempt = TestAttempt.objects.create(
                test=test,
                student_profile=taker.get('student_profile'),
                student=taker['student'],
                user=taker['user'],
                student_name=taker['name'],
                student_email=taker['email'],
                question_order=q_ids,
                started_at=now,
                expires_at=now + timedelta(minutes=test.duration_minutes),
                ip_address=get_client_ip(request),
            )

    ordered_questions = _get_ordered_questions_for_attempt(active_attempt)
    saved_map = {
        sa.question_id: sa
        for sa in StudentAnswer.objects.filter(attempt=active_attempt)
    }

    return JsonResponse({
        'status': 'success',
        'attempt_token': str(active_attempt.attempt_token),
        'student_name': active_attempt.student_name,
        'test': {
            'id': test.id,
            'title': test.title,
            'category_name': test.category.name,
            'duration_minutes': test.duration_minutes,
            'total_questions': len(ordered_questions),
            'total_marks': float(sum((q.marks for q in ordered_questions), Decimal('0.00'))),
            'enable_negative_marking': test.enable_negative_marking,
            'negative_marks_per_wrong': float(test.negative_marks_per_wrong),
            'passing_percentage': float(test.passing_percentage),
        },
        'remaining_seconds': active_attempt.remaining_seconds,
        'questions': [
            _serialize_question_for_student(q, saved_map.get(q.id))
            for q in ordered_questions
        ],
    })


def test_save_answer_api(request):
    """Persist an answer selection during an active test attempt."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    taker = _get_authenticated_test_taker(request)
    if not taker:
        return JsonResponse({'status': 'error', 'code': 'auth_required', 'message': 'Authentication required.'}, status=401)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

    attempt_token = (data.get('attempt_token') or '').strip()
    question_id = data.get('question_id')
    if not attempt_token or not question_id:
        return JsonResponse({'status': 'error', 'message': 'Attempt token and question ID are required.'}, status=400)

    attempt = TestAttempt.objects.select_related('test').filter(attempt_token=attempt_token).first()
    if not attempt:
        return JsonResponse({'status': 'error', 'message': 'Test attempt not found.'}, status=404)

    if not _attempt_belongs_to_taker(attempt, taker):
        return JsonResponse({'status': 'error', 'message': 'You are not authorized for this attempt.'}, status=403)

    if attempt.status != 'in_progress':
        return JsonResponse({'status': 'error', 'code': 'already_submitted', 'message': 'This test has already been submitted.'}, status=409)

    if timezone.now() > attempt.expires_at + timedelta(seconds=15):
        return JsonResponse({'status': 'error', 'code': 'time_expired', 'message': 'Test time has expired.'}, status=400)

    ordered_questions = _get_ordered_questions_for_attempt(attempt)
    if not any(q.id == int(question_id) if str(question_id).isdigit() else False for q in ordered_questions):
        return JsonResponse({'status': 'error', 'message': 'Invalid question for this test attempt.'}, status=400)

    payload_map = {
        str(question_id): {
            'selected_option_id': data.get('selected_option_id'),
            'text_answer': data.get('text_answer', ''),
        }
    }
    _upsert_attempt_answers(attempt, payload_map, ordered_questions)
    return JsonResponse({
        'status': 'success',
        'remaining_seconds': attempt.remaining_seconds,
    })


def test_submit_api(request):
    """
    Validate, verify answers on the server, calculate marks/negative marking/percentage,
    and persist TestResult. Prevents duplicate submissions and late tampering.
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    taker = _get_authenticated_test_taker(request)
    if not taker:
        return JsonResponse({'status': 'error', 'code': 'auth_required', 'message': 'Authentication required.'}, status=401)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

    attempt_token = (data.get('attempt_token') or '').strip()
    if not attempt_token:
        return JsonResponse({'status': 'error', 'message': 'Attempt token is required.'}, status=400)

    answers_payload = data.get('answers') or {}
    auto_submitted = bool(data.get('auto_submitted'))

    try:
        uuid.UUID(attempt_token)
    except ValueError:
        return JsonResponse({'status': 'error', 'message': 'Invalid attempt token.'}, status=400)

    with transaction.atomic():
        attempt = (
            TestAttempt.objects.select_for_update()
            .select_related('test', 'test__category')
            .filter(attempt_token=attempt_token)
            .first()
        )
        if not attempt:
            return JsonResponse({'status': 'error', 'message': 'Test attempt not found.'}, status=404)

        if not _attempt_belongs_to_taker(attempt, taker):
            return JsonResponse({'status': 'error', 'message': 'You are not authorized to submit this attempt.'}, status=403)

        if attempt.status != 'in_progress' or TestResult.objects.filter(attempt=attempt).exists():
            existing_result = TestResult.objects.filter(attempt=attempt).select_related('test', 'test__category', 'attempt').first()
            if existing_result:
                return JsonResponse({
                    'status': 'error',
                    'code': 'already_submitted',
                    'message': 'Duplicate submission blocked. This test attempt has already been submitted.',
                    'result': _serialize_test_result(existing_result, include_review=attempt.test.show_result_details),
                }, status=409)
            return JsonResponse({'status': 'error', 'code': 'already_submitted', 'message': 'This attempt is already closed.'}, status=409)

        now = timezone.now()
        grace_deadline = attempt.expires_at + timedelta(seconds=15)
        ordered_questions = _get_ordered_questions_for_attempt(attempt)

        if now > grace_deadline:
            # Server duration enforcement: reject late unsaved client answers past grace deadline
            result = _grade_and_create_result(attempt, status='expired', submitted_at=attempt.expires_at)
            return JsonResponse({
                'status': 'success',
                'time_expired': True,
                'message': 'Test duration expired on the server. Previously saved answers have been evaluated.',
                'result': _serialize_test_result(result, include_review=attempt.test.show_result_details),
            })

        _upsert_attempt_answers(attempt, answers_payload, ordered_questions)
        final_status = 'expired' if auto_submitted else 'submitted'
        effective_submit_time = min(now, attempt.expires_at)
        result = _grade_and_create_result(attempt, status=final_status, submitted_at=effective_submit_time)

    return JsonResponse({
        'status': 'success',
        'time_expired': False,
        'message': 'Test submitted and evaluated successfully.',
        'result': _serialize_test_result(result, include_review=attempt.test.show_result_details),
    })


def test_result_api(request, attempt_token):
    """Fetch a previously completed TestResult for the authenticated owner."""
    if request.method != 'GET':
        return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)

    taker = _get_authenticated_test_taker(request)
    if not taker:
        return JsonResponse({'status': 'error', 'code': 'auth_required', 'message': 'Authentication required.'}, status=401)

    attempt = TestAttempt.objects.select_related('test', 'test__category').filter(attempt_token=attempt_token).first()
    if not attempt:
        return JsonResponse({'status': 'error', 'message': 'Result not found.'}, status=404)

    if not _attempt_belongs_to_taker(attempt, taker):
        return JsonResponse({'status': 'error', 'message': 'Unauthorized access to test result.'}, status=403)

    if attempt.status == 'in_progress':
        return JsonResponse({'status': 'error', 'message': 'This test attempt has not been submitted yet.'}, status=400)

    result = TestResult.objects.filter(attempt=attempt).select_related('test', 'test__category', 'attempt').first()
    if not result:
        return JsonResponse({'status': 'error', 'message': 'Result record not found.'}, status=404)

    return JsonResponse({
        'status': 'success',
        'result': _serialize_test_result(result, include_review=attempt.test.show_result_details),
    })


def skill_certificate_pdf(request, certificate_id):
    """
    Dynamically generates and serves an official Maurya Technical Skill Test PDF Certificate.
    Strictly enforces that the certificate is valid and the linked TestResult is PASS.
    """
    clean_id = (certificate_id or '').strip()
    skill_cert = get_object_or_404(
        SkillTestCertificate.objects.select_related('result', 'test', 'student_profile'),
        certificate_id__iexact=clean_id,
        is_valid=True,
    )
    if not skill_cert.result or not skill_cert.result.passed or skill_cert.result_status != 'PASS':
        return HttpResponse("Certificate is only available for candidates who passed the test.", status=403)

    from .certificate_generator import generate_skill_test_certificate_pdf
    pdf_buffer = generate_skill_test_certificate_pdf(skill_cert)

    action = request.GET.get('action', 'inline')
    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    filename = f"Maurya_Skill_Certificate_{skill_cert.certificate_id}.pdf"
    if action == 'download':
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
    else:
        response['Content-Disposition'] = f'inline; filename="{filename}"'
    return response





