import os
import sys
import random
import django

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'maurya_technical.settings')
django.setup()

from core.models import EngineeringNote
from core.notes_data import SUBJECTS_DB
from core.notes_generator import generate_subject_notes_pdf

DRIVE_LINK_TEMPLATES = [
    "https://drive.google.com/file/d/1MT_{code}_Handwritten_StudyNotes_2026/view?usp=sharing",
    "https://drive.google.com/uc?export=download&id=1MauryaTech_{code}_Notes2026",
    "https://drive.google.com/drive/folders/1MT_AKTU_BTEUP_{code}_PDF?usp=drive_link"
]

def populate():
    print("Starting Engineering Notes population...")
    notes_dir = os.path.join('media', 'notes_pdfs')
    os.makedirs(notes_dir, exist_ok=True)

    created_count = 0
    updated_count = 0

    for course_k, branches in SUBJECTS_DB.items():
        for branch_k, semesters in branches.items():
            for sem_n, subs in semesters.items():
                calc_year = min(4, (sem_n + 1) // 2)
                for sub in subs:
                    code = sub.get('code', '').strip().upper()
                    name = sub.get('name', '')
                    hindi = sub.get('hindi', '')
                    units = sub.get('units', [])
                    pages = sub.get('pages', 50)
                    size = sub.get('size', '15.0 MB')

                    # Build rich notes content ("koi random likh de do")
                    desc_lines = []
                    desc_lines.append(f"=== {name} ({code}) Official Study Notes ===")
                    desc_lines.append(f"Course: {course_k.upper()} | Branch: {branch_k.upper()} | Semester: {sem_n}")
                    desc_lines.append("\n[SYLLABUS UNITS & DETAILED TOPICS]")
                    for idx, u in enumerate(units, 1):
                        desc_lines.append(f"Unit {idx}: {u}")
                        desc_lines.append(f"  • Key Concepts: Detailed derivations, standard definitions, and physical interpretations.")
                        desc_lines.append(f"  • Mathematical Equations: Core formulations and step-by-step problem solving methods.")
                        desc_lines.append(f"  • Exam Importance: 20 marks questions frequently asked in AKTU & BTEUP.")

                    desc_lines.append("\n[IMPORTANT PREVIOUS YEAR QUESTIONS (PYQ)]")
                    desc_lines.append(f"1. Explain the fundamental laws and governing principles of {name}.")
                    desc_lines.append(f"2. Derive the system transfer function and state boundary conditions.")
                    desc_lines.append(f"3. Numerical Analysis: Calculate efficiency, load characteristics, and loss factors.")
                    desc_lines.append(f"4. Modern industrial applications and standard safety specifications.")
                    desc_lines.append(f"5. Short notes on transient response, maintenance, and diagnostic testing.")

                    desc_lines.append("\n[REVISION SUMMARY & STUDY TIPS]")
                    desc_lines.append("• Review summary formula tables before exams.")
                    desc_lines.append("• Draw neat schematic circuit and system diagrams with proper labels.")
                    desc_lines.append("• Contact Maurya Technical Alambagh Lucknow for Winter Training & Placement Assistance.")

                    full_description = "\n".join(desc_lines)
                    random_downloads = random.randint(180, 940)
                    drive_url = random.choice(DRIVE_LINK_TEMPLATES).format(code=code)

                    # Relative pdf path for FileField
                    pdf_rel_path = f"notes_pdfs/{code}_Notes_MauryaTechnical.pdf"
                    pdf_full_path = os.path.join(notes_dir, f"{code}_Notes_MauryaTechnical.pdf")

                    # Generate PDF if not exists
                    if not os.path.exists(pdf_full_path):
                        try:
                            generate_subject_notes_pdf(code, pdf_full_path)
                        except Exception as e:
                            print(f"Error generating PDF for {code}: {e}")

                    note_obj, created = EngineeringNote.objects.update_or_create(
                        subject_code=code,
                        defaults={
                            'title': name,
                            'course': course_k,
                            'branch': branch_k,
                            'year': calc_year,
                            'semester': sem_n,
                            'hindi_title': hindi,
                            'description': full_description,
                            'pdf_file': pdf_rel_path if os.path.exists(pdf_full_path) else None,
                            'external_pdf_url': drive_url,
                            'file_size': size,
                            'total_pages': pages,
                            'is_handwritten': True,
                            'has_pyq': True,
                            'is_active': True,
                            'downloads_count': random_downloads,
                        }
                    )

                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

    print(f"Population finished! Created: {created_count}, Updated: {updated_count}, Total in DB: {EngineeringNote.objects.count()}")

if __name__ == '__main__':
    populate()
