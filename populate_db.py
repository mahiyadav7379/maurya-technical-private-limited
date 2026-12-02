import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'maurya_technical.settings')
django.setup()

from core.models import Placement, Branch, TeamMember

def populate():
    print("Populating Real Placements Data...")

    # Clear previous sample placements
    Placement.objects.all().delete()

    placements_data = [
        {
            "student_name": "Annu Singh",
            "course_taken": "Python with Django & Web Development",
            "company_name": "NIVRAJ Software Solutions (P) Ltd.",
            "designation": "Software Developer",
            "package": "5.8 LPA",
            "student_image_url": "/static/images/placement_annu_singh.png",
            "placed_year": 2026
        },
        {
            "student_name": "Kanti Pal",
            "course_taken": "Full Stack Web Development",
            "company_name": "Vartax Global Technologies Pvt. Ltd.",
            "designation": "Software Engineer",
            "package": "6.2 LPA",
            "student_image_url": "/static/images/placement_kanti_pal.png",
            "placed_year": 2026
        },
        {
            "student_name": "Saloni Katara",
            "course_taken": "Python & Data Analytics",
            "company_name": "Vartax Global Technologies Pvt. Ltd.",
            "designation": "Web Developer",
            "package": "5.5 LPA",
            "student_image_url": "/static/images/placement_saloni_katara.png",
            "placed_year": 2026
        },
        {
            "student_name": "Neha Maurya",
            "course_taken": "Python with Django",
            "company_name": "TCS (Tata Consultancy Services)",
            "designation": "Backend Engineer",
            "package": "6.0 LPA",
            "student_image_url": "/static/images/maurya_event_1.jpg",
            "placed_year": 2026
        },
        {
            "student_name": "Priya Sharma",
            "course_taken": "MERN Stack Development",
            "company_name": "Wipro Technologies",
            "designation": "Frontend Developer",
            "package": "5.2 LPA",
            "student_image_url": "/static/images/maurya_event_3.jpg",
            "placed_year": 2026
        },
        {
            "student_name": "Amit Kumar",
            "course_taken": "Full Stack Development",
            "company_name": "Infosys",
            "designation": "Software Engineer",
            "package": "5.5 LPA",
            "student_image_url": "/static/images/maurya_event_5.jpg",
            "placed_year": 2026
        }
    ]

    for p in placements_data:
        placement = Placement.objects.create(**p)
        print(f"Added Placement: {placement.student_name} at {placement.company_name}")

    print("Placements population completed successfully!")

    # Populate Team / Leadership
    print("Populating Team & Director Data...")
    TeamMember.objects.update_or_create(
        name="Vivek Kushawaha",
        defaults={
            "role": "Founder & Director",
            "qualification": "M.Tech / B.Tech (EE)",
            "organization": "Maurya Technical Private Limited",
            "tech_stack": "Academic & Industry Leadership / Electrical & IT Engineering",
            "bio": "Founder & Director of Maurya Technical Private Limited, Assistant Professor, Dean Student Welfare & Head of Department (Electrical Engineering) at M.G. Institute of Management & Technology, Lucknow (Affiliated to Dr. APJ Abdul Kalam Technical University Lucknow).",
            "phone": "+91 88878 39689",
            "email": "info@mauryatechnical.com",
            "image_url": "/static/images/director_vivek_kushawaha.png",
            "display_order": 0,
            "show_on_home": False,
            "is_active": True,
        }
    )

    core_team_data = [
        {
            "name": "Miss. Ayushi Singh",
            "role": "Assistant Director",
            "qualification": "Diploma, B.Tech (CSE)",
            "organization": "Maurya Technical Private Limited",
            "tech_stack": "Academic Operations & Technical Management",
            "bio": "Assistant Director at Maurya Technical Private Limited, overseeing student training programs and institutional coordination.",
            "image_url": "/static/images/team_ayushi_singh.png",
            "display_order": 1,
            "show_on_home": True,
            "is_active": True,
        },
        {
            "name": "Miss. Sanyogita Rauniyar",
            "role": "Center Incharge",
            "qualification": "Diploma, B.Tech (CSE)",
            "organization": "Maurya Technical Private Limited",
            "tech_stack": "Center Administration & Trainee Mentorship",
            "bio": "Center Incharge at Maurya Technical Private Limited, managing daily center operations, batch schedules, and student support.",
            "image_url": "/static/images/team_sangeeta_rautiya.png",
            "display_order": 2,
            "show_on_home": True,
            "is_active": True,
        },
        {
            "name": "Miss. Kajal Chauhan",
            "role": "Center Manager",
            "qualification": "Diploma, B.Tech (CSE)",
            "organization": "Maurya Technical Private Limited",
            "tech_stack": "Center Management & Student Counseling",
            "bio": "Center Manager at Maurya Technical Private Limited, leading admissions, lab coordination, and training quality.",
            "image_url": "/static/images/team_kapil_chauhan.png",
            "display_order": 3,
            "show_on_home": True,
            "is_active": True,
        },
    ]
    for member_data in core_team_data:
        name = member_data["name"]
        TeamMember.objects.update_or_create(name=name, defaults=member_data)
        print(f"Synced Team Member: {name}")
    print("Populating Branches Data...")
    Branch.objects.all().delete()
    branches_data = [
        {
            "city": "Lucknow",
            "branch_name": "Maurya Technical Private Limited (Main Head Office)",
            "address": "Alambagh, Lucknow, Uttar Pradesh - 226005",
            "phone": "+91 88582 98247",
            "email": "director@mauryatechnical.in",
            "is_head_office": True,
        },
        {
            "city": "Gorakhpur",
            "branch_name": "Maurya Technical Private Limited (Gorakhpur Center)",
            "address": "Civil Lines / Golghar, Near Railway Station, Gorakhpur, Uttar Pradesh - 273001",
            "phone": "+91 88582 98247",
            "email": "director@mauryatechnical.in",
            "is_head_office": False,
        },
        {
            "city": "Ghaziabad",
            "branch_name": "Maurya Technical Private Limited (Ghaziabad Center)",
            "address": "RDC Raj Nagar, Near Metro Station, Ghaziabad, Uttar Pradesh - 201001",
            "phone": "+91 88582 98247",
            "email": "director@mauryatechnical.in",
            "is_head_office": False,
        },
        {
            "city": "Varanasi",
            "branch_name": "Maurya Technical Private Limited (Varanasi Center)",
            "address": "Sigra / Rathyatra, Near Cantt Railway Station, Varanasi, Uttar Pradesh - 221002",
            "phone": "+91 88582 98247",
            "email": "director@mauryatechnical.in",
            "is_head_office": False,
        },
        {
            "city": "Noida",
            "branch_name": "Maurya Technical Private Limited (Noida Center)",
            "address": "Sector 62 / Sector 18, Near Electronic City Metro, Noida, Uttar Pradesh - 201301",
            "phone": "+91 88582 98247",
            "email": "director@mauryatechnical.in",
            "is_head_office": False,
        },
    ]
    for b in branches_data:
        Branch.objects.create(**b)
        print(f"Added Branch: {b['city']}")
    print("Branches population completed successfully!")

if __name__ == '__main__':
    populate()
