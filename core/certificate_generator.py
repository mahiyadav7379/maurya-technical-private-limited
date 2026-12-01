import os
import io
from datetime import date
from django.conf import settings
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch


def draw_geometric_decorations(c, width, height):
    """
    Draws the geometric angular accents seen in the Maurya Technical certificate:
    - Top Right navy blue corner triangle and red accent stripe
    - Bottom Left navy blue corner triangle and red accent stripe
    - Thin outer border with inner margin
    """
    # Base white canvas
    c.setFillColor(colors.HexColor("#FFFFFF"))
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Top-right navy block & red accent
    # Navy polygon at top right
    navy = colors.HexColor("#1A2B49")
    red = colors.HexColor("#D32F2F")
    orange_banner = colors.HexColor("#E23E28")

    # Top Right Navy triangle/polygon
    p = c.beginPath()
    p.moveTo(width - 160, height)
    p.lineTo(width, height)
    p.lineTo(width, height - 70)
    p.close()
    c.setFillColor(navy)
    c.drawPath(p, fill=1, stroke=0)

    # Top Right Red slant stripe
    p2 = c.beginPath()
    p2.moveTo(width - 180, height)
    p2.lineTo(width - 160, height)
    p2.lineTo(width, height - 70)
    p2.lineTo(width, height - 85)
    p2.close()
    c.setFillColor(red)
    c.drawPath(p2, fill=1, stroke=0)

    # Bottom Left Navy polygon
    p3 = c.beginPath()
    p3.moveTo(0, 0)
    p3.lineTo(160, 0)
    p3.lineTo(0, 75)
    p3.close()
    c.setFillColor(navy)
    c.drawPath(p3, fill=1, stroke=0)

    # Bottom Left Red slant stripe
    p4 = c.beginPath()
    p4.moveTo(160, 0)
    p4.lineTo(180, 0)
    p4.lineTo(0, 90)
    p4.lineTo(0, 75)
    p4.close()
    c.setFillColor(red)
    c.drawPath(p4, fill=1, stroke=0)

    # Border frame
    c.setStrokeColor(colors.HexColor("#D1D5DB"))
    c.setLineWidth(1)
    c.rect(18, 18, width - 36, height - 36, fill=0, stroke=1)


def draw_official_stamp(c, x, y, radius=36):
    """
    Draws the circular official stamp 'MAURYA TECHNICAL PRIVATE LIMITED - LUCKNOW'
    with Director text in center
    """
    c.saveState()
    stamp_color = colors.HexColor("#1C2C4A")
    c.setStrokeColor(stamp_color)
    c.setFillColor(stamp_color)
    c.setLineWidth(1.5)

    # Outer circle
    c.circle(x, y, radius, stroke=1, fill=0)
    # Inner circle
    c.setLineWidth(0.8)
    c.circle(x, y, radius - 4, stroke=1, fill=0)
    # Center circle
    c.circle(x, y, radius - 15, stroke=1, fill=0)

    # Curved/circular text simulation
    c.setFont("Helvetica-Bold", 5)
    c.drawCentredString(x, y + radius - 11, "MAURYA TECHNICAL")
    c.drawCentredString(x, y - radius + 7, "PRIVATE LIMITED")

    # Stars
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(x - radius + 9, y, "*")
    c.drawCentredString(x + radius - 9, y, "*")

    # Center text
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(x, y + 3, "DIRECTOR")
    c.setFont("Helvetica-Bold", 4.5)
    c.drawCentredString(x, y - 5, "LUCKNOW")

    c.restoreState()


def draw_msme_emblem(c, x, y):
    """
    Draws a stylized MSME badge / Government of India emblem
    """
    c.saveState()
    # Circular emblem with Ashoka pillar outline representation
    c.setStrokeColor(colors.HexColor("#374151"))
    c.setFillColor(colors.HexColor("#374151"))
    c.setLineWidth(1)
    c.circle(x, y + 10, 18, stroke=1, fill=0)

    c.setFont("Helvetica-Bold", 5.5)
    c.drawCentredString(x, y + 20, "सत्यमेव जयते")
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(x, y + 10, "MSME")
    c.setFont("Helvetica", 4.5)
    c.drawCentredString(x, y + 3, "सूक्ष्म, लघु एवं मध्यम उद्यम")
    c.drawCentredString(x, y - 4, "Micro, Small & Medium Enterprises")
    c.restoreState()


def generate_maurya_certificate_pdf(certificate):
    """
    Generates the exact Summer Internship / Industrial Training Certificate
    matching Maurya Technical Pvt. Ltd. official physical layout in Landscape Letter/A4 format.
    """
    buffer = io.BytesIO()
    # Landscape Letter: 11 x 8.5 inches (792 x 612 pt)
    page_w, page_h = landscape(letter)
    c = canvas.Canvas(buffer, pagesize=landscape(letter))

    # 1. Background & Corner Geometry
    draw_geometric_decorations(c, page_w, page_h)

    # Colors
    navy_text = colors.HexColor("#1A2B49")
    red_accent = colors.HexColor("#D32F2F")
    dark_gray = colors.HexColor("#2C3E50")
    light_gray = colors.HexColor("#6B7280")

    # 2. Header Meta info (S.N. | CERTIFICATE NO. | ISSUE DATE)
    c.setFont("Helvetica-Bold", 8)
    c.setFillColor(navy_text)
    
    sn_val = certificate.serial_no or f"26{certificate.id or 604:03d}"
    c.drawString(35, page_h - 38, f"S.N. {sn_val}")

    cert_num = certificate.certificate_number or f"MT-2026-{1000 + (certificate.id or 1)}"
    c.drawCentredString(page_w / 2, page_h - 38, f"CERTIFICATE NO. {cert_num.upper()}")

    # Format Issue Date (e.g. 10 AUGUST 2026)
    if certificate.issue_date:
        iss_date_str = certificate.issue_date.strftime("%d %B %Y").upper()
    else:
        iss_date_str = date.today().strftime("%d %B %Y").upper()
    c.drawRightString(page_w - 35, page_h - 38, f"ISSUE DATE: {iss_date_str}")

    # Thin separator line under meta header
    c.setStrokeColor(colors.HexColor("#E5E7EB"))
    c.setLineWidth(0.8)
    c.line(35, page_h - 44, page_w - 35, page_h - 44)

    # 3. Logo & Company Name Block
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "maurya_official_logo.png")
    if not os.path.exists(logo_path):
        logo_path = os.path.join(settings.BASE_DIR, "static", "images", "maurya_brand_logo_full.png")
    if not os.path.exists(logo_path):
        logo_path = os.path.join(settings.BASE_DIR, "static", "images", "maurya_logo.png")

    center_x = page_w / 2

    # Draw Red "M" Block or official logo
    logo_w, logo_h = 56, 56
    logo_y = page_h - 110
    logo_x = center_x - 190

    if os.path.exists(logo_path):
        try:
            c.drawImage(logo_path, logo_x, logo_y, width=logo_w, height=logo_h, preserveAspectRatio=True, mask='auto')
        except Exception:
            # Fallback red stylized M
            c.setFillColor(red_accent)
            c.rect(logo_x, logo_y, logo_w, logo_h, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 36)
            c.drawCentredString(logo_x + (logo_w / 2), logo_y + 12, "M")
    else:
        c.setFillColor(red_accent)
        c.rect(logo_x, logo_y, logo_w, logo_h, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 36)
        c.drawCentredString(logo_x + (logo_w / 2), logo_y + 12, "M")

    # Company Name beside logo
    c.setFillColor(red_accent)
    c.setFont("Helvetica-Bold", 26)
    c.drawString(logo_x + logo_w + 14, page_h - 80, "MAURYA TECHNICAL PVT. LTD.")

    c.setFillColor(colors.HexColor("#1F2937"))
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(logo_x + logo_w + 14, page_h - 96, "Registered with the Ministry of Corporate Affairs, Government of India")

    c.setFillColor(light_gray)
    c.setFont("Helvetica", 7.5)
    c.drawString(logo_x + logo_w + 14, page_h - 108, "Our industry offers complete design solutions across web, machine, circuit, building, interior, textile and fashion")

    # 4. Program Title: SUMMER INTERNSHIP PROGRAM
    c.setFillColor(colors.HexColor("#111827"))
    c.setFont("Helvetica-Bold", 15)
    c.drawCentredString(center_x, page_h - 138, "SUMMER INTERNSHIP PROGRAM")

    # 5. Red Rounded Banner: INDUSTRIAL TRAINING CERTIFICATE
    banner_w = 400
    banner_h = 28
    banner_x = center_x - (banner_w / 2)
    banner_y = page_h - 176

    c.setFillColor(colors.HexColor("#DF3426"))
    # Rounded rectangle
    c.roundRect(banner_x, banner_y, banner_w, banner_h, 14, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(center_x, banner_y + 8, "INDUSTRIAL TRAINING CERTIFICATE")

    # 6. "THIS CERTIFICATE IS PRESENTED TO"
    c.setFillColor(navy_text)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawCentredString(center_x, page_h - 198, "THIS CERTIFICATE IS PRESENTED TO")

    # 7. Student Name & Father's Name (Underlined / Highlighted)
    student_name = (certificate.student_name or "").upper()
    father_name = (certificate.father_name or "").upper()
    if father_name:
        full_display_name = f"{student_name} D/O {father_name}" if "KUMARI" in student_name or "SANIYA" in student_name or "MISS" in student_name else f"{student_name} S/O {father_name}"
    else:
        full_display_name = student_name

    c.setFillColor(colors.HexColor("#111827"))
    c.setFont("Helvetica-Bold", 17)
    c.drawCentredString(center_x, page_h - 228, full_display_name)

    # Dotted line under student name
    name_line_w = max(340, len(full_display_name) * 11)
    name_line_x1 = center_x - (name_line_w / 2)
    name_line_x2 = center_x + (name_line_w / 2)

    c.setStrokeColor(colors.HexColor("#374151"))
    c.setLineWidth(1)
    c.setDash([2, 3])
    c.line(name_line_x1, page_h - 236, name_line_x2, page_h - 236)
    c.setDash([])  # Reset dash

    # 8. Certificate Description Text (Matching image lines exactly)
    duration_str = (certificate.training_duration or "45 DAYS").upper()
    course_str = (certificate.course_name or "C++").upper()
    
    # Dates formatting
    st_date = certificate.start_date.strftime("%d %B %Y").upper() if certificate.start_date else "26 JUNE 2026"
    en_date = certificate.end_date.strftime("%d %B %Y").upper() if certificate.end_date else "09 AUGUST 2026"

    c.setFillColor(colors.HexColor("#1F2937"))
    c.setFont("Helvetica", 10.5)

    line1 = "From Maurya Technical Private Limited in recognition of his/her efforts and achievements for"
    c.drawCentredString(center_x, page_h - 264, line1)

    # Line 2 with underlined duration & course
    line2_prefix = "successfully completing the "
    line2_mid = " industrial training in "

    # We draw centered line 2 with highlighted parts
    c.drawCentredString(
        center_x, 
        page_h - 285, 
        f"successfully completing the   {duration_str}   industrial training in   {course_str}"
    )
    # Underline duration and course
    c.setStrokeColor(colors.HexColor("#111827"))
    c.setLineWidth(0.8)
    c.setDash([1, 2])
    # Approximate underline positions
    c.line(center_x - 100, page_h - 289, center_x - 30, page_h - 289)
    c.line(center_x + 95, page_h - 289, center_x + 175, page_h - 289)

    # Line 3 with date range
    c.setDash([])
    c.drawCentredString(
        center_x, 
        page_h - 306, 
        f"conducted from   {st_date}   to   {en_date}"
    )
    c.setDash([1, 2])
    c.line(center_x - 85, page_h - 310, center_x + 5, page_h - 310)
    c.line(center_x + 35, page_h - 310, center_x + 140, page_h - 310)
    c.setDash([])

    # 9. Bottom Section: Signatures, Stamps, Seals
    # Left Side: MSME Emblem
    draw_msme_emblem(c, 110, 85)

    # Right Side: Official Stamp & Managing Director Signature
    stamp_x = page_w - 230
    draw_official_stamp(c, stamp_x, 90, radius=32)

    # Director Signature Line & Title
    c.setFillColor(navy_text)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawCentredString(page_w - 110, 82, "Managing Director")
    c.setFont("Helvetica", 7.5)
    c.drawCentredString(page_w - 110, 71, "Maurya Technical Pvt. Ltd.")

    # Stylized Director Signature script
    c.setFont("Times-BoldItalic", 12)
    c.drawCentredString(page_w - 110, 97, "Rupam Maurya")

    # 10. Official Footer Bar (CIN, Address, Website, Email)
    c.setStrokeColor(colors.HexColor("#E5E7EB"))
    c.setLineWidth(0.8)
    c.line(35, 45, page_w - 35, 45)

    c.setFont("Helvetica-Bold", 6.5)
    c.setFillColor(red_accent)
    c.drawString(38, 30, "Reg. No.: U85490UP2024PTC206711")

    c.setFillColor(dark_gray)
    c.setFont("Helvetica", 6.5)
    c.drawString(200, 30, "• Near Singar Nagar Metro, Alambagh, Lucknow")
    c.drawString(405, 30, "• www.mauryatechnical.in")
    c.drawString(565, 30, "• director@mauryatechnical.in")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
