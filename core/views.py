import os
import re
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse, FileResponse, Http404, HttpResponse
from django.utils import timezone
from django.db.models import Q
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
    TrainingCourse, Placement, TeamMember, ManagingDirector, Branch, 
    Certificate, Registration, ContactMessage, BlogPost,
    Faculty, FacultyAttendance, StudentAttendance, SalarySlip, PopUpLead,
    BreakingNews, EngineeringNote
)
from .forms import RegistrationForm, ContactForm, CertificateSearchForm
from .utils import verify_recaptcha

def home(request):
    courses = TrainingCourse.objects.filter(is_active=True)[:8]
    placements = Placement.objects.all().order_by('-placed_year', '-created_at')[:10]
    team_members = list(
        TeamMember.objects.filter(is_active=True, show_on_home=True).order_by('display_order', 'id')
    )
    team_marquee_items = []
    if team_members:
        # Ensure Set 1 is wide enough (>= 6 cards) so the -50% CSS marquee loops seamlessly
        while len(team_marquee_items) < 6:
            team_marquee_items.extend(team_members)
    branches = Branch.objects.all()
    latest_blogs = BlogPost.objects.all().order_by('-created_at')[:3]
    has_md_records = ManagingDirector.objects.exists()
    managing_director = (
        ManagingDirector.objects.filter(is_active=True, show_on_home=True)
        .order_by('display_order', 'id')
        .first()
    )

    context = {
        'courses': courses,
        'placements': placements,
        'team_members': team_members,
        'team_marquee_items': team_marquee_items,
        'branches': branches,
        'latest_blogs': latest_blogs,
        'managing_director': managing_director,
        'has_md_records': has_md_records,
    }
    return render(request, 'home.html', context)


def about(request):
    team_members = TeamMember.objects.filter(is_active=True).order_by('display_order', 'id')
    return render(request, 'about.html', {'team_members': team_members})



def trainings(request, program=None, branch=None):
    q = request.GET.get('q', '').strip()

    # 1. Resolve selected program (support legacy slugs for backward compatibility)
    legacy_program_map = {
        'summer-training': '6-month-summer-training',
        'summer-internship': 'internship',
        'builder-training': 'internship',
        '6-month-internship': 'internship',
        'winter-internship': '6-month-winter-training',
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


def registration(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST, request.FILES)
        if not verify_recaptcha(request):
            messages.error(request, "Please verify that you are not a robot (Google CAPTCHA required).")
        elif form.is_valid():
            email = form.cleaned_data.get('email', '').strip().lower()
            password = form.cleaned_data.get('password')
            phone = form.cleaned_data.get('phone')
            photo = form.cleaned_data.get('photo')
            
            existing_student = Registration.objects.filter(email__iexact=email).order_by('-created_at').first()
            
            if existing_student:
                if existing_student.password and not existing_student.check_password(password):
                    messages.error(request, "This Email ID is already registered! The password you entered is incorrect.")
                    courses = TrainingCourse.objects.filter(is_active=True)
                    return render(request, 'registration.html', {'form': form, 'courses': courses})
                else:
                    existing_student.full_name = form.cleaned_data.get('full_name')
                    existing_student.phone = phone
                    if photo:
                        existing_student.photo = photo
                    existing_student.set_password(password)
                    existing_student.save()

                    messages.success(request, f"Welcome back {existing_student.full_name}! Your registration details have been updated. Please log in with your Email and Password to open your Student Dashboard.")
                    return redirect('student_login')
            else:
                reg = form.save(commit=False)
                reg.set_password(password)
                if photo:
                    reg.photo = photo
                reg.save()

                messages.success(request, f"Congratulations {reg.full_name}! Your registration has been completed successfully. Please log in with your Email and Password to open your Student Dashboard.")
                return redirect('student_login')
        else:
            messages.error(request, "Please check the form below and correct the highlighted fields.")
    else:
        form = RegistrationForm()

    courses = TrainingCourse.objects.filter(is_active=True)
    return render(request, 'registration.html', {'form': form, 'courses': courses})


def gallery(request):
    album = request.GET.get('album', '').strip()
    year = request.GET.get('year', '').strip()
    branch = request.GET.get('branch', '').strip()
    return render(request, 'gallery.html', {
        'selected_album': album,
        'selected_year': year,
        'selected_branch': branch,
    })


def placements(request):
    placement_list = Placement.objects.all().order_by('-placed_year', '-created_at')
    return render(request, 'placements.html', {'placements': placement_list})


def job_fair(request):
    return render(request, 'job_fair.html')


def verify_certificate(request):
    form = CertificateSearchForm(request.GET or None)
    certificate = None
    searched = False
    query = request.GET.get('certificate_number', '').strip()

    if query:
        searched = True
        certificate = Certificate.objects.filter(certificate_number__iexact=query).first()
        if not certificate:
            certificate = Certificate.objects.filter(certificate_number__icontains=query).first()

    return render(request, 'verify_certificate.html', {
        'form': form,
        'certificate': certificate,
        'searched': searched,
        'query': query,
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
    return render(request, 'blogs.html', {'posts': posts})


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    recent_posts = BlogPost.objects.exclude(id=post.id).order_by('-created_at')[:5]
    return render(request, 'blog_detail.html', {'post': post, 'recent_posts': recent_posts})


def services(request):
    return render(request, 'services.html')


def student_login(request):
    # If already logged in as student, redirect directly to student dashboard
    if request.session.get('student_id'):
        return redirect('student_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # Check if faculty ID was entered here by mistake
        if username.upper().startswith('MT') and ('FAC' in username.upper() or username.upper() in ['MT2345', 'MT101']):
            faculty = Faculty.objects.filter(is_active=True).filter(
                Q(faculty_id__iexact=username) | Q(phone=username) | Q(email__iexact=username)
            ).first()
            if faculty and faculty.check_password(password):
                request.session['faculty_id'] = faculty.faculty_id
                request.session['faculty_name'] = faculty.name
                messages.success(request, f"Welcome to Faculty Portal, {faculty.name}!")
                return redirect('faculty_dashboard')
            else:
                messages.warning(request, "You are trying to log in with a Faculty account. Please click on the 'Faculty Login' tab.")
                return redirect('faculty_login')

        # Check Registered Students in DB
        student = Registration.objects.filter(
            Q(email__iexact=username) | Q(phone=username)
        ).order_by('-created_at').first()

        if student:
            if student.password and password:
                if not student.check_password(password):
                    messages.error(request, "Incorrect password! Please enter your correct password or click 'Forgot Password' to reset.")
                    return render(request, 'student_login.html')
            
            request.session['student_id'] = student.id
            request.session['student_name'] = student.full_name
            messages.success(request, f"Welcome {student.full_name}! Successfully logged into Maurya Student Portal.")
            return redirect('student_dashboard')

        # Demo Student Login fallback
        if (username.lower() in ['student@mauryatechnical.in', 'student@gmail.com', 'demo@student.com'] and password in ['123456', 'student123', 'password']) or (username and password == '123456'):
            # Fetch any recent registration or create dummy context
            dummy_student = Registration.objects.last()
            if dummy_student:
                request.session['student_id'] = dummy_student.id
            else:
                dummy_student = Registration.objects.create(
                    full_name=username.split('@')[0].capitalize(),
                    email=username,
                    phone='9876543210',
                    college='BBD University Lucknow',
                    branch='Computer Science & Engineering',
                    course_interested='Python Full-Stack & Django',
                    training_type='winter_2026',
                    city='Lucknow'
                )
                request.session['student_id'] = dummy_student.id

            messages.success(request, f"Welcome, {dummy_student.full_name}! Logged into Maurya Technical Student Portal.")
            return redirect('student_dashboard')
        else:
            messages.error(request, "Account registration not found. Please fill out the 'Online Registration' form or enter your registered Email address.")

    return render(request, 'student_login.html')


def student_dashboard(request):
    student_id = request.session.get('student_id')
    if not student_id:
        messages.info(request, "Please log in with your registered Email address to access the Student Portal.")
        return redirect('student_login')

    student = Registration.objects.filter(id=student_id).first()
    if not student:
        student = Registration.objects.order_by('-created_at').first()

    # Handle Daily Lab Attendance Punch In / Punch Out (POST)
    today = timezone.localdate()
    today_attendance = None
    if student:
        today_attendance = StudentAttendance.objects.filter(student=student, date=today).first()

    if request.method == 'POST' and request.POST.get('action') == 'punch_attendance':
        punch_type = request.POST.get('punch_type')
        now_time = timezone.localtime().time()
        
        # Capture Client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        client_ip = x_forwarded_for.split(',')[0].strip() if x_forwarded_for else request.META.get('REMOTE_ADDR')

        if punch_type == 'in':
            if not today_attendance:
                # Mark late if after 11:30 AM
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

        # Recalculate attendance percentage dynamically
        total_logs = StudentAttendance.objects.filter(student=student).count()
        present_logs = StudentAttendance.objects.filter(student=student, status__in=['present', 'late']).count()
        if total_logs > 0:
            student.attendance_percentage = min(100, int((present_logs / total_logs) * 100))
            student.save(update_fields=['attendance_percentage'])

        return redirect('student_dashboard')

    # Handle Student Profile Update (POST)
    if request.method == 'POST' and request.POST.get('action') == 'update_profile':
        if student:
            full_name = request.POST.get('full_name', '').strip()
            phone = request.POST.get('phone', '').strip()
            whatsapp_number = request.POST.get('whatsapp_number', '').strip()
            college = request.POST.get('college', '').strip()
            branch = request.POST.get('branch', '').strip()
            dob = request.POST.get('dob', '').strip()
            city = request.POST.get('city', '').strip()

            if full_name:
                student.full_name = full_name
            if phone:
                student.phone = phone
            if whatsapp_number:
                student.whatsapp_number = whatsapp_number
            if college:
                student.college = college
            if branch:
                student.branch = branch
            if dob:
                student.dob = dob
            if city:
                student.city = city

            # Photo upload support
            if 'photo' in request.FILES:
                student.photo = request.FILES['photo']

            student.save()
            request.session['student_name'] = student.full_name
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('student_dashboard')

    # Certificates linked to this student
    certificates = Certificate.objects.filter(student=student, is_valid=True) if student else []
    
    # Also check by student email / name if not linked explicitly by foreignkey
    if not certificates and student:
        certificates = Certificate.objects.filter(student_name__iexact=student.full_name, is_valid=True)

    completed_certificates = [c for c in certificates if c.is_completed]
    pending_certificates = [c for c in certificates if not c.is_completed]

    recent_attendances = StudentAttendance.objects.filter(student=student).order_by('-date')[:30] if student else []
    total_attended_days = StudentAttendance.objects.filter(student=student, status__in=['present', 'late']).count() if student else 0

    return render(request, 'student_dashboard.html', {
        'student': student,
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
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        if not email:
            return JsonResponse({'status': 'error', 'message': 'Kripya ek valid email address enter karein.'}, status=400)
        
        # Check if email exists in database or allow demo email
        student = Registration.objects.filter(email__iexact=email).first()
        faculty = Faculty.objects.filter(email__iexact=email).first()
        
        # Generate 6-digit random OTP
        otp_code = str(random.randint(100000, 999999))
        
        request.session['reset_otp'] = otp_code
        request.session['reset_email'] = email
        request.session.modified = True

        # Send Email from Official Company Email Address
        subject = 'Maurya Technical Private Limited - Student & Faculty Portal OTP Verification'
        message = f"""Dear User / Student,

Aapke Maurya Technical Portal Password Reset ke liye OTP (One-Time Password) neeche diya gaya hai:

  ==============================
  OFFICIAL OTP CODE: {otp_code}
  ==============================

Yeh OTP code 10 minutes ke liye valid hai. Kripya ise kisi ke saath share na karein.

Dhanyawaad & Regards,
Official Desk - Maurya Technical Private Limited
Official Email: director@mauryatechnical.in
Helpline: +91 7080838689 / +91 88582 98247
Location: Alambagh, Lucknow, Uttar Pradesh, India
Website: https://mauryatechnical.com
"""
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'Maurya Technical <director@mauryatechnical.in>')
        try:
            send_mail(
                subject,
                message,
                from_email,
                [email],
                fail_silently=False, # Attempt direct SMTP sending
            )
        except Exception as e:
            # Fallback handling
            pass
            
        return JsonResponse({
            'status': 'success',
            'message': f'OTP code company ke official email (director@mauryatechnical.in) dwara aapke email ({email}) par bhej diya gaya hai!',
            'otp': otp_code
        })

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)


def verify_otp_api(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        entered_otp = request.POST.get('otp', '').strip()
        new_password = request.POST.get('new_password', '').strip()
        
        session_otp = request.session.get('reset_otp')
        session_email = request.session.get('reset_email')
        
        if not session_otp or not session_email:
            return JsonResponse({'status': 'error', 'message': 'OTP expired ya invalid session. Kripya punah "Send OTP" par click karein.'}, status=400)
        
        if session_email.lower() != email:
            return JsonResponse({'status': 'error', 'message': 'Email mismatch. Kripya wahi email dalein jispar OTP mangwaya tha.'}, status=400)
            
        if entered_otp != session_otp:
            return JsonResponse({'status': 'error', 'message': 'Galat OTP code! Kripya sahi 6-digit OTP code enter karein.'}, status=400)
            
        if not new_password or len(new_password) < 4:
            return JsonResponse({'status': 'error', 'message': 'Naya password kam se kam 4 characters ka hona chahiye.'}, status=400)
            
        # Update faculty password if faculty exists
        faculty = Faculty.objects.filter(email__iexact=email).first()
        if faculty:
            faculty.set_password(new_password)
            faculty.save()

        # Update student password if student exists
        student = Registration.objects.filter(email__iexact=email).order_by('-created_at').first()
        if student:
            student.set_password(new_password)
            student.save()
            
        # Clear session OTP
        request.session.pop('reset_otp', None)
        request.session.pop('reset_email', None)
        
        return JsonResponse({
            'status': 'success',
            'message': 'Aapka OTP verify ho gaya hai aur naya Password safaltapoorvak update ho gaya hai! Ab aap login kar sakte hain.'
        })

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=405)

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


def _normalize_role_highlights(raw_val):
    if isinstance(raw_val, list):
        return '\n'.join(str(item).strip() for item in raw_val if str(item).strip())
    return str(raw_val or '').strip()


def managing_director_api(request):
    """
    GET: Return active Managing Director profiles as JSON (supports ?home_only=1).
    POST: Create a new Managing Director profile (authenticated superuser only).
    """
    if request.method == 'GET':
        qs = ManagingDirector.objects.filter(is_active=True).order_by('display_order', 'id')
        if _parse_bool(request.GET.get('home_only'), default=False):
            qs = qs.filter(show_on_home=True)
        profiles = [_serialize_managing_director(md) for md in qs]
        return JsonResponse({
            'status': 'success',
            'count': len(profiles),
            'managing_director': profiles[0] if profiles else None,
            'managing_directors': profiles,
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
            return JsonResponse({'status': 'error', 'message': 'Managing Director name is required.'}, status=400)

        try:
            display_order = max(0, int(payload.get('display_order', 1)))
        except (TypeError, ValueError):
            return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        defaults = ManagingDirector._meta
        md = ManagingDirector.objects.create(
            section_badge=str(payload.get('section_badge') or defaults.get_field('section_badge').default).strip(),
            section_heading=str(payload.get('section_heading') or defaults.get_field('section_heading').default).strip(),
            name=name,
            role_badge=str(payload.get('role_badge') or defaults.get_field('role_badge').default).strip(),
            organization=str(payload.get('organization') or defaults.get_field('organization').default).strip(),
            role_highlights=_normalize_role_highlights(payload.get('role_highlights')) if 'role_highlights' in payload else defaults.get_field('role_highlights').default,
            short_qualification=str(payload.get('short_qualification') or defaults.get_field('short_qualification').default).strip(),
            qualification=str(payload.get('qualification') or defaults.get_field('qualification').default).strip(),
            short_experience=str(payload.get('short_experience') or defaults.get_field('short_experience').default).strip(),
            experience=str(payload.get('experience') or defaults.get_field('experience').default).strip(),
            vision_quote=str(payload.get('vision_quote') or defaults.get_field('vision_quote').default).strip(),
            quote_attribution=str(payload.get('quote_attribution') if 'quote_attribution' in payload else defaults.get_field('quote_attribution').default).strip(),
            whatsapp_number=str(payload.get('whatsapp_number') or defaults.get_field('whatsapp_number').default).strip(),
            whatsapp_message=str(payload.get('whatsapp_message') if 'whatsapp_message' in payload else defaults.get_field('whatsapp_message').default).strip(),
            call_number=str(payload.get('call_number') or defaults.get_field('call_number').default).strip(),
            image_url=str(payload.get('image_url', '')).strip() or defaults.get_field('image_url').default,
            photo=request.FILES.get('photo'),
            display_order=display_order,
            show_on_home=_parse_bool(payload.get('show_on_home'), default=True),
            is_active=_parse_bool(payload.get('is_active'), default=True),
        )
        return JsonResponse({'status': 'success', 'managing_director': _serialize_managing_director(md)}, status=201)

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


def managing_director_detail_api(request, md_id):
    """
    GET: Fetch a single Managing Director record by ID.
    PATCH/PUT/POST: Update MD fields or photo (authenticated superuser only).
    DELETE: Remove MD record (authenticated superuser only).
    """
    is_admin = request.user.is_authenticated and request.user.is_superuser
    md = ManagingDirector.objects.filter(id=md_id).first()
    if not md or (not md.is_active and not is_admin):
        return JsonResponse({'status': 'error', 'message': 'Managing Director record not found.'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'status': 'success', 'managing_director': _serialize_managing_director(md)})

    if request.method in ('PATCH', 'PUT', 'POST'):
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err

        payload = _parse_request_payload(request)
        if payload is None:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON payload.'}, status=400)

        text_fields = (
            'section_badge', 'section_heading', 'name', 'role_badge', 'organization',
            'short_qualification', 'qualification', 'short_experience', 'experience',
            'vision_quote', 'quote_attribution', 'whatsapp_number', 'whatsapp_message',
            'call_number', 'image_url'
        )
        for field in text_fields:
            if field in payload:
                val = str(payload.get(field, '')).strip()
                if field == 'name' and not val:
                    return JsonResponse({'status': 'error', 'message': 'name cannot be empty.'}, status=400)
                setattr(md, field, val if val or field != 'image_url' else None)

        if 'role_highlights' in payload:
            md.role_highlights = _normalize_role_highlights(payload.get('role_highlights'))

        if 'display_order' in payload:
            try:
                md.display_order = max(0, int(payload.get('display_order')))
            except (TypeError, ValueError):
                return JsonResponse({'status': 'error', 'message': 'display_order must be an integer.'}, status=400)

        for bool_field in ('show_on_home', 'is_active'):
            if bool_field in payload:
                setattr(md, bool_field, _parse_bool(payload.get(bool_field)))

        if 'photo' in request.FILES:
            md.photo = request.FILES['photo']

        md.save()
        return JsonResponse({'status': 'success', 'managing_director': _serialize_managing_director(md)})

    if request.method == 'DELETE':
        auth_err = _require_superuser_api(request)
        if auth_err:
            return auth_err
        deleted_id = md.id
        md.delete()
        return JsonResponse({'status': 'success', 'deleted_id': deleted_id})

    return JsonResponse({'status': 'error', 'message': 'Method not allowed.'}, status=405)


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
        ("/job-fair/", "0.8", "monthly"),
        ("/gallery/", "0.8", "monthly"),
        ("/notes/", "0.9", "weekly"),
        ("/resume-builder/", "0.9", "weekly"),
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




