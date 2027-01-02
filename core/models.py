import uuid
from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password


class TrainingCourse(models.Model):
    DURATION_CHOICES = (
        ('6_weeks', '06 Weeks / 45 Days'),
        ('6_months', '06 Months Industrial Training'),
        ('both', '45 Days & 06 Months'),
    )

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    category = models.CharField(max_length=100, default='Software Development')
    duration = models.CharField(max_length=50, choices=DURATION_CHOICES, default='both')
    badge_text = models.CharField(max_length=100, default='WINTER TRAINING 2026')
    short_description = models.TextField()
    full_description = models.TextField(blank=True)
    features = models.TextField(help_text="Comma separated key features", default="100% Job Oriented, Live Project, Industry Experts")
    fee_45_days = models.CharField(max_length=50, default='₹4,000', help_text="Fee for 45 Days / 6 Weeks")
    fee_6_months = models.CharField(max_length=50, default='₹18,000', help_text="Fee for 06 Months Industrial Training")
    photo = models.FileField(upload_to='course_photos/', blank=True, null=True, help_text="Upload course banner/photo directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Image URL or static path")
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/maurya_official_logo.webp')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_features_list(self):
        if not self.features:
            return []
        return [f.strip() for f in self.features.split(',') if f.strip()]

    def __str__(self):
        return self.title


class Placement(models.Model):
    student_name = models.CharField(max_length=150)
    course_taken = models.CharField(max_length=150, default='Python with Django')
    company_name = models.CharField(max_length=150)
    designation = models.CharField(max_length=150, default='Software Engineer')
    package = models.CharField(max_length=50, default='4.5 LPA')
    photo = models.FileField(upload_to='placement_photos/', blank=True, null=True, help_text="Upload placed student poster directly")
    student_image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    placed_year = models.IntegerField(default=2026)
    display_order = models.PositiveIntegerField(default=1)
    show_on_home = models.BooleanField(default=True, help_text="Show in Home Page 'Recent Placement Success' marquee")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', '-placed_year', '-created_at']

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.student_image_url, '/static/images/placement_annu_singh.webp')

    def __str__(self):
        return f"{self.student_name} - {self.company_name}"


class TeamMember(models.Model):
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=150, help_text="Badge title e.g. Assistant Director, Center Incharge, Center Manager")
    qualification = models.CharField(max_length=200, blank=True, default='Diploma, B.Tech (CSE)', help_text="e.g. Diploma, B.Tech (CSE)")
    organization = models.CharField(max_length=200, blank=True, default='Maurya Technical Private Limited', help_text="e.g. Maurya Technical Private Limited")
    tech_stack = models.CharField(max_length=200, blank=True, default='', help_text="e.g. Full Stack Developer / Python Trainer")
    bio = models.TextField(blank=True, default='')
    phone = models.CharField(max_length=20, default='9198483820')
    email = models.EmailField(default='info@mauryatechnical.com')
    photo = models.FileField(upload_to='team_photos/', blank=True, null=True, help_text="Upload team member photo directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    display_order = models.PositiveIntegerField(default=1, help_text="Lower number appears first in the carousel")
    show_on_home = models.BooleanField(default=True, help_text="Show in Home Page 'Meet Our Team' carousel")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/director_vivek_kushawaha.webp')

    def __str__(self):
        return f"{self.name} ({self.role})"


def _photo_file_exists(photo_field):
    """Return True if a FieldFile has a name and its backing file exists in storage."""
    if not photo_field or not getattr(photo_field, 'name', ''):
        return False
    try:
        return photo_field.storage.exists(photo_field.name)
    except Exception:
        return False


def _resolve_photo_src(photo_field, image_url, default_path=''):
    """Return uploaded file URL (when present in storage), fallback image_url, or default static path."""
    if _photo_file_exists(photo_field):
        try:
            return photo_field.url
        except Exception:
            pass
    if image_url:
        return image_url
    return default_path


def _split_non_empty_lines(raw_text):
    """Return stripped non-empty lines from a multiline text field."""
    if not raw_text:
        return []
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def _build_whatsapp_url(whatsapp_number, whatsapp_message):
    """Build a normalized WhatsApp click-to-chat URL."""
    from urllib.parse import quote
    digits = ''.join(ch for ch in (whatsapp_number or '') if ch.isdigit()) or '918887839689'
    msg = quote(whatsapp_message or 'Hello Maurya Technical')
    return f"https://wa.me/{digits}?text={msg}"


class Director(models.Model):
    """Backend table for the Founder & Director showcase section."""

    PILLAR_STYLES = (
        ('bg-danger', 'fa-university text-white'),
        ('bg-warning text-dark', 'fa-laptop-code'),
        ('bg-success', 'fa-users-cog text-white'),
        ('bg-primary', 'fa-award text-white'),
    )

    section_badge = models.CharField(
        max_length=120,
        default="LEADERSHIP & FOUNDER'S DESK",
        help_text="Top eyebrow badge text"
    )
    section_heading = models.CharField(
        max_length=150,
        default='Meet Our Founder & Director',
        help_text="Main section heading"
    )
    name = models.CharField(max_length=150, default='Vivek Kushawaha')
    role_badge = models.CharField(
        max_length=100,
        default='Founder & Director',
        help_text="Corner badge on Director card"
    )
    organization = models.CharField(
        max_length=200,
        default='Maurya Technical Pvt. Ltd.'
    )
    short_qualification = models.CharField(
        max_length=120,
        default='Diploma, B.Tech, M.Tech, Ph.D (pursuing)',
        help_text="Compact qualification pill on photo card"
    )
    role_highlights = models.TextField(
        default=(
            "Founder & Director\n"
            "Diploma, B.Tech, M.Tech, Ph.D (pursuing)\n"
            "Assistant Professor\n"
            "Dean Student Welfare & HOD (EE)\n"
            "MGIMT Lucknow (AKTU)"
        ),
        blank=True,
        help_text="One badge per line (displayed as role pills under Director name)"
    )
    vision_quote = models.TextField(
        default=(
            "Our mission at Maurya Technical Private Limited is transforming technical graduates "
            "into enterprise-ready software engineers through practical live projects, advanced "
            "curriculum in Python, Django, AI & CAD, and direct industry mentorship."
        )
    )
    quote_attribution = models.CharField(
        max_length=150,
        default='Founder & Director',
        blank=True
    )
    strategic_pillars = models.TextField(
        default=(
            "AKTU Academic Affiliation | Dean Student Welfare & HOD at MGIMT Lucknow\n"
            "Live Industrial Training | Hands-on practical training on real-time software\n"
            "5000+ Students Mentored | B.Tech, Diploma, BCA, MCA & M.Tech candidates\n"
            "Assured Placement Support | 500+ active recruitment partners across India"
        ),
        blank=True,
        help_text="One pillar per line in 'Title | Subtitle' format"
    )
    linkedin_url = models.CharField(
        max_length=500,
        blank=True,
        default='https://www.linkedin.com/in/vivek-kushawaha-696609234?utm_source=share_via&utm_content=profile&utm_medium=member_android'
    )
    instagram_url = models.CharField(
        max_length=500,
        blank=True,
        default='https://www.instagram.com/maurya_technical_pvt_ltd?utm_source=qr&stkn=dnV6ODdmM3MwN2pj'
    )
    whatsapp_number = models.CharField(
        max_length=20,
        default='918887839689',
        help_text="Digits with country code, e.g. 918887839689"
    )
    whatsapp_message = models.CharField(
        max_length=300,
        default='Hello Director Sir / Maurya Technical, I want to know about industrial training',
        blank=True
    )
    photo = models.FileField(
        upload_to='director_photos/',
        blank=True,
        null=True,
        help_text="Upload Director photo directly"
    )
    image_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        default='/static/images/director_vivek_kushawaha.webp',
        help_text="Or static path / external image URL"
    )
    display_order = models.PositiveIntegerField(default=1)
    show_on_home = models.BooleanField(default=True, help_text="Show Director section on Home Page")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Director'
        verbose_name_plural = 'Directors'

    @property
    def has_uploaded_photo(self):
        return _photo_file_exists(self.photo)

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/director_vivek_kushawaha.webp')

    @property
    def badges_list(self):
        return _split_non_empty_lines(self.role_highlights)

    @property
    def pillars_list(self):
        pillars = []
        for idx, line in enumerate(_split_non_empty_lines(self.strategic_pillars)):
            title, _, subtitle = line.partition('|')
            badge_cls, icon_cls = self.PILLAR_STYLES[idx % len(self.PILLAR_STYLES)]
            pillars.append({
                'title': title.strip(),
                'subtitle': subtitle.strip(),
                'badge_class': badge_cls,
                'icon_class': icon_cls,
            })
        return pillars

    @property
    def whatsapp_url(self):
        return _build_whatsapp_url(self.whatsapp_number, self.whatsapp_message)

    def __str__(self):
        return f"{self.name} ({self.role_badge})"


class ManagingDirector(models.Model):
    section_badge = models.CharField(
        max_length=120,
        default='EXECUTIVE LEADERSHIP & MD DESK',
        help_text="Top eyebrow badge text"
    )
    section_heading = models.CharField(
        max_length=150,
        default='Meet Our Managing Director',
        help_text="Main section heading"
    )
    name = models.CharField(max_length=150, default='Mrs. Rupam Maurya')
    role_badge = models.CharField(
        max_length=100,
        default='Managing Director (MD)',
        help_text="Corner badge on MD card"
    )
    organization = models.CharField(
        max_length=200,
        default='Maurya Technical Pvt. Ltd.'
    )
    role_highlights = models.TextField(
        default=(
            "Managing Director (MD) • Maurya Technical Pvt. Ltd.\n"
            "Corporate Operations Lead\n"
            "Strategic Management\n"
            "MBA Professional"
        ),
        blank=True,
        help_text="One badge per line (displayed as role pills under MD name)"
    )
    short_qualification = models.CharField(
        max_length=80,
        default='MBA',
        help_text="Compact qualification pill on photo card"
    )
    qualification = models.CharField(
        max_length=200,
        default='Master of Business Administration (MBA)',
        help_text="Full qualification shown in detail box"
    )
    short_experience = models.CharField(
        max_length=80,
        default='7 Years Experience',
        help_text="Compact experience pill on photo card"
    )
    experience = models.CharField(
        max_length=200,
        default='07 Years Industry Experience',
        help_text="Full experience shown in detail box"
    )
    vision_quote = models.TextField(
        default=(
            "Our core vision at Maurya Technical Private Limited is creating world-class opportunities "
            "for technical aspirants through structured industrial programs, strong corporate alignments, "
            "and strategic academic leadership. We are committed to building India's finest technical workforce."
        )
    )
    quote_attribution = models.CharField(
        max_length=150,
        default='Managing Director (MD) • MBA',
        blank=True
    )
    whatsapp_number = models.CharField(
        max_length=20,
        default='918887839689',
        help_text="Digits with country code, e.g. 918887839689"
    )
    whatsapp_message = models.CharField(
        max_length=300,
        default='Hello Mrs. Rupam Maurya / Maurya Technical, I want to know about industrial training and corporate programs',
        blank=True
    )
    call_number = models.CharField(
        max_length=20,
        default='+918887839689'
    )
    photo = models.FileField(
        upload_to='md_photos/',
        blank=True,
        null=True,
        help_text="Upload MD photo directly"
    )
    image_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        default='/static/images/md_rupam_maurya.webp',
        help_text="Or static path / external image URL"
    )
    display_order = models.PositiveIntegerField(default=1)
    show_on_home = models.BooleanField(default=True, help_text="Show MD section on Home Page")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Managing Director (MD)'
        verbose_name_plural = 'Managing Directors (MD)'

    @property
    def has_uploaded_photo(self):
        return _photo_file_exists(self.photo)

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/md_rupam_maurya.webp')

    @property
    def badges_list(self):
        return _split_non_empty_lines(self.role_highlights)

    @property
    def whatsapp_url(self):
        return _build_whatsapp_url(self.whatsapp_number, self.whatsapp_message)

    def __str__(self):
        return f"{self.name} ({self.role_badge})"


class Branch(models.Model):
    city = models.CharField(max_length=100)
    branch_name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=50)
    email = models.EmailField(default='info@mauryatechnical.com')
    is_head_office = models.BooleanField(default=False)
    map_embed_url = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.city} - {self.branch_name}"


class Certificate(models.Model):
    student = models.ForeignKey('Registration', on_delete=models.CASCADE, related_name='certificates', null=True, blank=True, help_text="Select enrolled registered student")
    serial_no = models.CharField(max_length=50, blank=True, null=True, default='26604', help_text="e.g. 26604")
    certificate_number = models.CharField(max_length=100, unique=True, help_text="e.g. MT-2026-1004")
    student_name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150, blank=True, null=True, help_text="e.g. PAPPU ALI")
    course_name = models.CharField(max_length=200, help_text="e.g. C++ or Python Full Stack")
    training_duration = models.CharField(max_length=100, default='45 DAYS', help_text="e.g. 45 DAYS or 6 MONTHS")
    start_date = models.DateField(null=True, blank=True, help_text="Training start date")
    end_date = models.DateField(null=True, blank=True, help_text="Training end date")
    issue_date = models.DateField(help_text="Certificate issue date")
    grade = models.CharField(max_length=20, default='A+')
    pdf_file = models.FileField(upload_to='certificates/', blank=True, null=True, help_text="Upload certificate PDF or auto-generated PDF path")
    is_completed = models.BooleanField(default=False, help_text="Tick when course is completed by admin to release certificate to student")
    is_valid = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        # Auto-fill student_name if student linked and student_name is empty
        if self.student and not self.student_name:
            self.student_name = self.student.full_name
        # Auto-generate certificate number in requested format MT-2026-XXXX (e.g. MT-2026-1004)
        if not self.certificate_number:
            from datetime import date
            import re
            year = self.issue_date.year if self.issue_date else date.today().year
            prefix = f"MT-{year}-"
            max_num = 1000
            for num_str in Certificate.objects.filter(certificate_number__startswith=prefix).values_list('certificate_number', flat=True):
                match = re.search(r'MT-\d{4}-(\d+)', num_str)
                if match:
                    try:
                        val = int(match.group(1))
                        if val > max_num:
                            max_num = val
                    except ValueError:
                        pass
            self.certificate_number = f"MT-{year}-{max_num + 1}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_number} - {self.student_name}"


class Registration(models.Model):
    TRAINING_TYPE_CHOICES = (
        ('winter_2026', 'Winter Training 2026'),
        ('summer_2026', 'Summer Training 2026'),
        ('6_months', '6 Months Industrial Training'),
        ('45_days', '45 Days Project Training'),
        ('online_batch', 'Online Live Batch'),
    )

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    dob = models.CharField(max_length=50, blank=True, null=True, help_text="Date of Birth")
    photo = models.FileField(upload_to='student_photos/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    whatsapp_number = models.CharField(max_length=15, blank=True, null=True)
    password = models.CharField(max_length=255, blank=True, null=True)
    college = models.CharField(max_length=200, blank=True, null=True)
    branch = models.CharField(max_length=100, blank=True, null=True, help_text="e.g. CS, IT, BCA, MCA, Diploma")
    year_of_study = models.CharField(max_length=50, default='3rd Year', blank=True, null=True)
    course_interested = models.CharField(max_length=150, default='General Training', blank=True, null=True)
    assigned_course = models.CharField(max_length=150, blank=True, null=True, help_text="Final course assigned by Admin for Training & Certificate")
    father_name = models.CharField(max_length=150, blank=True, null=True, help_text="Father's Name (Required for Official Certificate)")
    batch_name = models.CharField(max_length=100, default='Batch A - 2026', blank=True, null=True, help_text="Batch Name / Code (e.g. Batch A, Summer Batch 2026)")
    batch_timing = models.CharField(max_length=100, default='10:00 AM - 12:00 PM', blank=True, null=True, help_text="Daily Class Timing (e.g. 10:00 AM - 12:00 PM, 04:00 PM - 06:00 PM)")
    attendance_percentage = models.PositiveIntegerField(default=90, blank=True, null=True, help_text="Student Attendance Percentage (0 - 100)")
    training_status = models.CharField(max_length=50, default='ongoing', choices=(('ongoing', 'Training Ongoing'), ('completed', 'Training Completed'), ('pending', 'Admission Pending')), help_text="Current training status")
    start_date = models.DateField(blank=True, null=True, help_text="Training Start Date")
    end_date = models.DateField(blank=True, null=True, help_text="Training End Date")
    training_type = models.CharField(max_length=50, choices=TRAINING_TYPE_CHOICES, default='winter_2026', blank=True, null=True)
    city = models.CharField(max_length=100, default='Lucknow', blank=True, null=True)
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def set_password(self, raw_password):
        if raw_password:
            self.password = make_password(raw_password)

    def check_password(self, raw_password):
        if not self.password or not raw_password:
            return False
        if (
            self.password.startswith('pbkdf2_')
            or self.password.startswith('argon2')
            or self.password.startswith('bcrypt')
            or self.password.startswith('scrypt')
        ):
            return check_password(raw_password, self.password)
        return False

    def __str__(self):
        return f"{self.full_name} - {self.course_interested} ({self.phone})"


class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    subject = models.CharField(max_length=200, blank=True, null=True, default='General Inquiry')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject or 'General Inquiry'}"


class BlogPost(models.Model):
    title = models.CharField(max_length=250)
    slug = models.SlugField(unique=True, blank=True)
    author = models.CharField(max_length=100, default='Maurya Technical Team')
    summary = models.TextField()
    content = models.TextField()
    photo = models.FileField(upload_to='blog_photos/', blank=True, null=True, help_text="Upload blog cover photo directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/project_1_healthcare_erp.webp')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Faculty(models.Model):
    faculty_id = models.CharField(max_length=50, unique=True, help_text="Unique Faculty ID e.g. MT101 or MT-FAC-2026")
    name = models.CharField(max_length=150)
    password = models.CharField(max_length=255)
    designation = models.CharField(max_length=150, default="Senior Technical Trainer")
    department = models.CharField(max_length=100, default="Computer Science & IT")
    qualification = models.CharField(max_length=200, default="B.Tech, M.Tech")
    joining_date = models.DateField(default=timezone.now)
    phone = models.CharField(max_length=20, default="+91 88582 98247")
    email = models.EmailField(default="faculty@mauryatechnical.in")
    photo = models.CharField(max_length=500, blank=True, null=True, default="/static/images/director_vivek_kushawaha.webp")
    monthly_salary = models.DecimalField(max_digits=10, decimal_places=2, default=45000.00)
    bank_name = models.CharField(max_length=100, default="State Bank of India")
    account_number = models.CharField(max_length=50, default="XXXXXXXX4582")
    ifsc_code = models.CharField(max_length=30, default="SBIN0001234")
    pan_number = models.CharField(max_length=20, default="ABCDE1234F")
    blood_group = models.CharField(max_length=10, default="B+")
    emergency_contact = models.CharField(max_length=50, default="+91 7080838689")
    assigned_batches = models.TextField(blank=True, default="Python Full-Stack (10:00 AM - 12:00 PM), Data Analytics (02:00 PM - 04:00 PM)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        if self.password.startswith('pbkdf2_') or self.password.startswith('argon2') or self.password.startswith('bcrypt'):
            return check_password(raw_password, self.password)
        return self.password == raw_password

    def __str__(self):
        return f"{self.name} ({self.faculty_id}) - {self.designation}"


class FacultyAttendance(models.Model):
    STATUS_CHOICES = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('half_day', 'Half Day'),
        ('leave', 'Approved Leave'),
        ('holiday', 'Holiday / Sunday'),
    )
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    check_in = models.TimeField(blank=True, null=True)
    check_out = models.TimeField(blank=True, null=True)
    remarks = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        unique_together = ('faculty', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.faculty.name} - {self.date} ({self.get_status_display()})"


class StudentAttendance(models.Model):
    STATUS_CHOICES = (
        ('present', 'Present (On-Time)'),
        ('late', 'Late Arrival'),
        ('half_day', 'Half Day'),
        ('absent', 'Absent'),
    )
    student = models.ForeignKey(Registration, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(default=timezone.now)
    punch_in = models.TimeField(blank=True, null=True, help_text="Daily Lab Punch-in time")
    punch_out = models.TimeField(blank=True, null=True, help_text="Daily Lab Punch-out time")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    remarks = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'date')
        ordering = ['-date', '-created_at']
        verbose_name = 'Student Attendance'
        verbose_name_plural = 'Student Attendances'

    def __str__(self):
        return f"{self.student.full_name} - {self.date} ({self.get_status_display()})"

    @property
    def hours_spent(self):
        if self.punch_in and self.punch_out:
            from datetime import datetime, date
            dummy_date = date.today()
            t1 = datetime.combine(dummy_date, self.punch_in)
            t2 = datetime.combine(dummy_date, self.punch_out)
            diff = (t2 - t1).total_seconds()
            if diff > 0:
                hours = int(diff // 3600)
                minutes = int((diff % 3600) // 60)
                return f"{hours}h {minutes}m"
        return "-"


class SalarySlip(models.Model):
    STATUS_CHOICES = (
        ('paid', 'Paid'),
        ('pending', 'Pending Processing'),
    )
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='salary_slips')
    month_year = models.CharField(max_length=50, help_text="e.g. February 2026")
    pay_date = models.DateField(default=timezone.now)
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2, default=30000.00)
    hra = models.DecimalField(max_digits=10, decimal_places=2, default=8000.00)
    special_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=7000.00)
    bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    pf_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=1800.00)
    tds_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=500.00)
    other_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, default=42700.00)
    payment_mode = models.CharField(max_length=50, default="Bank Transfer (NEFT)")
    transaction_id = models.CharField(max_length=100, default="TXN-MT-202602-8858")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='paid')
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-pay_date']

    def __str__(self):
        return f"{self.faculty.name} - {self.month_year} - ₹{self.net_salary}"


class PopUpLead(models.Model):
    LEAD_TYPE_CHOICES = (
        ('job_seeking', 'Job Assistance & Placement'),
        ('btech_counselling', 'B.Tech / Diploma Counselling'),
        ('general_training', 'General Training Inquiry'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending / New'),
        ('contacted', 'Contacted by Counselor'),
        ('enrolled', 'Enrolled'),
        ('closed', 'Closed'),
    )
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    lead_type = models.CharField(max_length=30, choices=LEAD_TYPE_CHOICES, default='job_seeking')
    branch_or_stream = models.CharField(max_length=150, blank=True, null=True)
    college_or_city = models.CharField(max_length=150, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_lead_type_display()}) - {self.phone}"


class BreakingNews(models.Model):
    CATEGORY_CHOICES = (
        ('all', 'Polytechnic & B.Tech (Common)'),
        ('polytechnic', 'Polytechnic (BTEUP / Diploma)'),
        ('btech', 'B.Tech (AKTU / Engineering)'),
        ('exam_result', 'Exam Datesheet & Result'),
        ('job_internship', 'Job Fair & Placement'),
        ('scholarship', 'Scholarship & Admission'),
    )

    BADGE_COLOR_CHOICES = (
        ('danger', 'Red (Breaking / Urgent)'),
        ('warning', 'Yellow / Gold (Attention)'),
        ('primary', 'Blue (Official Notice)'),
        ('success', 'Green (Result / Jobs)'),
        ('dark', 'Dark (Important)'),
    )

    title = models.CharField(max_length=350, help_text="Breaking News Heading (मोटे अक्षरों में दिखेगा)")
    slug = models.SlugField(max_length=400, unique=True, blank=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='polytechnic')
    badge_text = models.CharField(max_length=60, default='BREAKING NEWS', help_text="e.g. BREAKING NEWS, RESULT OUT, DATE SHEET, ADMISSION 2026")
    badge_color = models.CharField(max_length=30, choices=BADGE_COLOR_CHOICES, default='danger')
    
    short_description = models.TextField(help_text="Short Summary / संक्षिप्त विवरण (शीर्षक के नीचे दिखने वाली मुख्य जानकारी)")
    full_content = models.TextField(help_text="Full Detailed Information (Read More / 'रीड मोर' करने पर खुलने वाली पूरी जानकारी)")
    
    official_link = models.URLField(max_length=500, blank=True, null=True, help_text="Official Website or Direct Portal Link (e.g. https://bteup.ac.in, https://aktu.ac.in)")
    official_link_label = models.CharField(max_length=150, default='ऑफिशियल वेबसाइट / लिंक पर जाएं', blank=True)
    attachment_file = models.FileField(upload_to='breaking_news_docs/', blank=True, null=True, help_text="Official Notice PDF / Circular File (Optional)")
    
    image = models.FileField(upload_to='breaking_news_images/', blank=True, null=True, help_text="Upload News Image / Banner (Optional)")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or Image URL")
    
    author_or_source = models.CharField(max_length=150, default='BTEUP & AKTU News Desk', help_text="e.g. BTEUP Lucknow, AKTU Portal, Maurya Technical")
    
    is_breaking = models.BooleanField(default=True, help_text="Show in Top Flashing Breaking Bar & Pulsing Tag")
    is_pinned = models.BooleanField(default=False, help_text="Pin to top of the page")
    is_active = models.BooleanField(default=True, help_text="Active / Visible on website")
    
    views_count = models.PositiveIntegerField(default=150, help_text="Number of reads / views")
    published_date = models.DateTimeField(default=timezone.now, help_text="News announcement date & time")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Polytechnic & B.Tech Breaking News'
        verbose_name_plural = 'Polytechnic & B.Tech Breaking News'
        ordering = ['-is_pinned', '-published_date', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:80]
            if not base_slug:
                base_slug = f"news-{int(timezone.now().timestamp())}"
            slug_candidate = base_slug
            count = 1
            while BreakingNews.objects.filter(slug=slug_candidate).exclude(pk=self.pk).exists():
                slug_candidate = f"{base_slug}-{count}"
                count += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title[:60]}"


class EngineeringNote(models.Model):
    COURSE_CHOICES = [
        ('btech', 'B.Tech (Degree)'),
        ('polytechnic', 'Polytechnic (Diploma)'),
    ]
    BRANCH_CHOICES = [
        ('ee', 'Electrical Engineering (EE)'),
        ('ce', 'Civil Engineering (CE)'),
        ('me', 'Mechanical Engineering (ME)'),
        ('cs', 'Computer Science & Engineering (CS/CSE)'),
    ]
    YEAR_CHOICES = [
        (1, '1st Year'),
        (2, '2nd Year'),
        (3, '3rd Year'),
        (4, '4th Year (B.Tech)'),
    ]
    SEMESTER_CHOICES = [
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7 (B.Tech)'),
        (8, 'Semester 8 (B.Tech)'),
    ]

    title = models.CharField(max_length=255, help_text="e.g. Basic Electrical Engineering Notes")
    subject_code = models.CharField(max_length=50, blank=True, null=True, help_text="e.g. KEE-101 / BAS-103")
    course = models.CharField(max_length=20, choices=COURSE_CHOICES, default='btech')
    branch = models.CharField(max_length=10, choices=BRANCH_CHOICES, default='ee')
    year = models.PositiveSmallIntegerField(choices=YEAR_CHOICES, default=1)
    semester = models.PositiveSmallIntegerField(choices=SEMESTER_CHOICES, default=1)
    
    hindi_title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True, help_text="Topics & Units covered")
    pdf_file = models.FileField(upload_to='notes_pdfs/', blank=True, null=True, help_text="Upload PDF notes document")
    external_pdf_url = models.URLField(max_length=500, blank=True, null=True, help_text="Or external Google Drive / direct link")
    file_size = models.CharField(max_length=50, default="15 MB", blank=True)
    total_pages = models.PositiveIntegerField(default=50, blank=True)
    is_handwritten = models.BooleanField(default=True)
    has_pyq = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    downloads_count = models.PositiveIntegerField(default=120)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Engineering Note'
        verbose_name_plural = 'Engineering Notes (B.Tech & Polytechnic)'
        ordering = ['course', 'branch', 'semester', 'subject_code']

    def __str__(self):
        return f"[{self.get_course_display()} - {self.get_branch_display()} Sem {self.semester}] {self.title}"


class TempUploadedPhoto(models.Model):
    """Stores validated temporary profile photos across validation errors and multi-step registration."""
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    session_key = models.CharField(max_length=64, db_index=True)
    file = models.FileField(upload_to='temp_uploads/')
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100, blank=True, default='')
    file_size = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def delete_with_file(self):
        if self.file:
            try:
                self.file.delete(save=False)
            except Exception:
                pass
        if self.pk:
            self.delete()

    @classmethod
    def cleanup_expired(cls, max_age_minutes=30):
        cutoff = timezone.now() - timedelta(minutes=max_age_minutes)
        for item in cls.objects.filter(created_at__lt=cutoff):
            item.delete_with_file()

    def __str__(self):
        return f"TempPhoto({self.original_name}, {self.token})"


class PendingRegistration(models.Model):
    """
    Holds unverified student registrations until Email OTP (and SMS OTP if configured) is verified.
    Prevents unverified/fake accounts from entering the active Registration table.
    """
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    session_key = models.CharField(max_length=64, blank=True, default='', db_index=True)
    full_name = models.CharField(max_length=150)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=15, db_index=True)
    password_hash = models.CharField(max_length=255)
    temp_photo = models.FileField(upload_to='temp_uploads/', blank=True, null=True)
    temp_photo_name = models.CharField(max_length=255, blank=True, default='')

    email_otp_hash = models.CharField(max_length=255, blank=True, default='')
    email_otp_expires_at = models.DateTimeField(null=True, blank=True)
    email_otp_sent_at = models.DateTimeField(null=True, blank=True)
    email_otp_attempts = models.PositiveSmallIntegerField(default=0)
    is_email_verified = models.BooleanField(default=False)

    phone_otp_hash = models.CharField(max_length=255, blank=True, default='')
    phone_otp_expires_at = models.DateTimeField(null=True, blank=True)
    phone_otp_sent_at = models.DateTimeField(null=True, blank=True)
    phone_otp_attempts = models.PositiveSmallIntegerField(default=0)
    is_phone_verified = models.BooleanField(default=False)

    ip_address = models.GenericIPAddressField(null=True, blank=True)
    resend_count = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ['-created_at']

    def set_email_otp(self, raw_otp, expiry_seconds=300):
        self.email_otp_hash = make_password(raw_otp)
        now = timezone.now()
        self.email_otp_sent_at = now
        self.email_otp_expires_at = now + timedelta(seconds=expiry_seconds)
        self.email_otp_attempts = 0

    def check_email_otp(self, raw_otp):
        if not self.email_otp_hash or not raw_otp:
            return False
        return check_password(raw_otp, self.email_otp_hash)

    def set_phone_otp(self, raw_otp, expiry_seconds=300):
        self.phone_otp_hash = make_password(raw_otp)
        now = timezone.now()
        self.phone_otp_sent_at = now
        self.phone_otp_expires_at = now + timedelta(seconds=expiry_seconds)
        self.phone_otp_attempts = 0

    def check_phone_otp(self, raw_otp):
        if not self.phone_otp_hash or not raw_otp:
            return False
        return check_password(raw_otp, self.phone_otp_hash)

    def delete_with_file(self):
        if self.temp_photo:
            try:
                self.temp_photo.delete(save=False)
            except Exception:
                pass
        if self.pk:
            self.delete()

    @classmethod
    def cleanup_expired(cls):
        now = timezone.now()
        for item in cls.objects.filter(expires_at__lt=now):
            item.delete_with_file()

    def __str__(self):
        return f"Pending({self.email}, {self.phone})"


class PasswordResetOTP(models.Model):
    """Stores hashed, expiring, attempt-limited password reset OTPs."""
    email = models.EmailField(db_index=True)
    otp_hash = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    resend_count = models.PositiveSmallIntegerField(default=0)
    expires_at = models.DateTimeField()
    last_sent_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def set_otp(self, raw_otp, expiry_seconds=300):
        self.otp_hash = make_password(raw_otp)
        now = timezone.now()
        self.last_sent_at = now
        self.expires_at = now + timedelta(seconds=expiry_seconds)
        self.attempts = 0
        self.is_used = False

    def check_otp(self, raw_otp):
        if not self.otp_hash or not raw_otp:
            return False
        return check_password(raw_otp, self.otp_hash)

    def __str__(self):
        return f"PasswordResetOTP({self.email}, used={self.is_used})"


class _ExecutiveLeadershipBase(models.Model):
    """Shared fields and helpers for executive leadership showcase tables."""

    section_badge = models.CharField(max_length=120, help_text="Top eyebrow badge text")
    section_heading = models.CharField(max_length=150, help_text="Main section heading")
    name = models.CharField(max_length=150)
    role_badge = models.CharField(max_length=100, help_text="Corner badge on profile card")
    organization = models.CharField(max_length=200, default='Maurya Technical Pvt. Ltd.')
    role_highlights = models.TextField(
        blank=True,
        help_text="One badge per line (displayed as role pills under name)"
    )
    short_qualification = models.CharField(max_length=120, blank=True, default='')
    qualification = models.CharField(max_length=200, blank=True, default='')
    short_designation_or_exp = models.CharField(max_length=120, blank=True, default='')
    designation_or_exp = models.CharField(max_length=200, blank=True, default='')
    vision_quote = models.TextField()
    quote_attribution = models.CharField(max_length=150, blank=True, default='')
    whatsapp_number = models.CharField(max_length=20, default='918887839689')
    whatsapp_message = models.CharField(max_length=300, blank=True, default='')
    call_number = models.CharField(max_length=20, default='+918887839689')
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    display_order = models.PositiveIntegerField(default=1)
    show_on_home = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    @property
    def has_uploaded_photo(self):
        return _photo_file_exists(getattr(self, 'photo', None))

    @property
    def badges_list(self):
        return _split_non_empty_lines(self.role_highlights)

    @property
    def whatsapp_url(self):
        return _build_whatsapp_url(self.whatsapp_number, self.whatsapp_message)

    def __str__(self):
        return f"{self.name} ({self.role_badge})"


class AdditionalDirector(_ExecutiveLeadershipBase):
    """Backend table for Additional Director leadership showcase."""

    photo = models.FileField(upload_to='additional_director_photos/', blank=True, null=True, help_text="Upload Additional Director photo directly")

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Additional Director'
        verbose_name_plural = 'Additional Directors'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/additional_director_deepak_maurya.webp')


class HRHead(_ExecutiveLeadershipBase):
    """Backend table for HR Head leadership showcase."""

    photo = models.FileField(upload_to='hr_head_photos/', blank=True, null=True, help_text="Upload HR Head photo directly")

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'HR Head'
        verbose_name_plural = 'HR Heads'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/hr_head_kirti_kushwaha.webp')


class GalleryAlbum(models.Model):
    """Backend table for Gallery year albums and Explore Collections tabs."""

    ALBUM_TYPE_CHOICES = (
        ('year_album', 'Main Year Album Card'),
        ('collection', 'Explore Collection Tab'),
        ('both', 'Both Main Card & Collection Tab'),
    )

    title = models.CharField(max_length=120, help_text="e.g. 2026 GALLERY, Farewell, MOU with College")
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    album_type = models.CharField(max_length=20, choices=ALBUM_TYPE_CHOICES, default='both')
    subtitle = models.CharField(max_length=200, blank=True, default='', help_text="Banner subtitle e.g. JOB FAIR & CAMPUS CEREMONIES")
    banner_color = models.CharField(max_length=20, default='#0284c7', help_text="Hex color e.g. #0284c7, #ff5722, #8B0000")
    target_collection_slug = models.CharField(
        max_length=120,
        blank=True,
        default='',
        help_text="Optional: if this year card has no direct photos, link to a collection slug (e.g. mou-with-college)"
    )
    cover_photo = models.FileField(upload_to='gallery_covers/', blank=True, null=True, help_text="Upload album cover photo directly")
    cover_image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Gallery Album / Collection'
        verbose_name_plural = 'Gallery Albums & Collections'

    @property
    def cover_src(self):
        return _resolve_photo_src(self.cover_photo, self.cover_image_url, '/static/images/maurya_event_1.webp')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.get_album_type_display()})"


class GalleryPhoto(models.Model):
    """Backend table for individual Gallery photos & Home Celebrations marquee."""

    CELEBRATION_BADGE_CHOICES = (
        ('bg-danger', 'Red'),
        ('bg-warning text-dark', 'Gold / Yellow'),
        ('bg-primary', 'Blue'),
        ('bg-success', 'Green'),
        ('bg-dark', 'Dark'),
    )

    album = models.ForeignKey(GalleryAlbum, on_delete=models.CASCADE, related_name='photos')
    tag = models.CharField(max_length=100, default='EVENT', help_text="Category tag e.g. FAREWELL, MOU WITH COLLEGE, Foundation Day")
    title = models.CharField(max_length=180, blank=True, default='', help_text="Short card heading e.g. Trophy & Honor Award")
    caption = models.CharField(max_length=300, help_text="Photo description / banner caption")
    photo = models.FileField(upload_to='gallery_photos/', blank=True, null=True, help_text="Upload photo directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    show_in_home_celebrations = models.BooleanField(
        default=False,
        help_text="Show in Home Page 'Foundation Day & Student Celebrations' marquee"
    )
    celebration_badge_color = models.CharField(max_length=30, choices=CELEBRATION_BADGE_CHOICES, default='bg-danger')
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Gallery Photo'
        verbose_name_plural = 'Gallery Photos'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/maurya_event_1.webp')

    def __str__(self):
        return f"{self.album.title} - {self.title or self.caption[:40]}"


class CampusPhoto(models.Model):
    """Backend table for Campus & Infrastructure photos on Home and About pages."""

    LOCATION_CHOICES = (
        ('home_marquee', 'Home Hero Campus Marquee'),
        ('about_showcase', 'About Page Main Campus Card'),
        ('both', 'Both Home & About'),
    )

    title = models.CharField(max_length=150, help_text="e.g. High-Tech Practical Lab")
    caption = models.CharField(max_length=250, blank=True, default='', help_text="Lightbox or subtitle caption")
    badge_icon = models.CharField(max_length=60, default='fas fa-building', help_text="FontAwesome class e.g. fas fa-desktop")
    location_section = models.CharField(max_length=30, choices=LOCATION_CHOICES, default='home_marquee')
    photo = models.FileField(upload_to='campus_photos/', blank=True, null=True, help_text="Upload campus photo directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Campus & Infrastructure Photo'
        verbose_name_plural = 'Campus & Infrastructure Photos'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/maurya_building_office.webp')

    def __str__(self):
        return f"{self.title} ({self.get_location_section_display()})"


class JobFairPhoto(models.Model):
    """Backend table for Technical Job Fair photo gallery cards."""

    title = models.CharField(max_length=200)
    description = models.TextField()
    top_badge = models.CharField(max_length=100, blank=True, default='')
    top_badge_class = models.CharField(max_length=40, default='bg-danger')
    top_badge_icon = models.CharField(max_length=50, default='fas fa-award')
    bottom_badge = models.CharField(max_length=100, blank=True, default='')
    bottom_badge_class = models.CharField(max_length=40, default='bg-dark')
    bottom_badge_icon = models.CharField(max_length=50, default='fas fa-users text-warning')
    photo = models.FileField(upload_to='job_fair_photos/', blank=True, null=True, help_text="Upload Job Fair photo directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Job Fair Photo'
        verbose_name_plural = 'Job Fair Photos'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/job_fair_desk.webp')

    def __str__(self):
        return self.title


class DevelopedProject(models.Model):
    """Backend table for Developed Software & Live Industrial Projects showcase."""

    title = models.CharField(max_length=200)
    home_card_title = models.CharField(max_length=150, blank=True, default='', help_text="Optional compact title for Home Page")
    category_badge = models.CharField(max_length=80, default='Enterprise ERP')
    category_badge_class = models.CharField(max_length=40, default='bg-danger')
    category_icon = models.CharField(max_length=50, default='fas fa-laptop-code')
    status_badge = models.CharField(max_length=80, default='Live Production')
    short_summary = models.CharField(max_length=300, help_text="Compact 1-2 line summary for Home Page card")
    full_description = models.TextField(help_text="Detailed description for Projects page")
    key_features = models.TextField(blank=True, default='', help_text="One key feature per line")
    tech_stack = models.CharField(max_length=300, default='Python, Django, PostgreSQL', help_text="Comma separated technologies")
    whatsapp_inquiry_text = models.CharField(max_length=300, blank=True, default='')
    photo = models.FileField(upload_to='project_photos/', blank=True, null=True, help_text="Upload project screenshot directly")
    image_url = models.CharField(max_length=500, blank=True, null=True, help_text="Or static path / external image URL")
    show_on_home = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Developed Project'
        verbose_name_plural = 'Developed Projects'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/project_1_healthcare_erp.webp')

    @property
    def features_list(self):
        return _split_non_empty_lines(self.key_features)

    @property
    def tech_list(self):
        if not self.tech_stack:
            return []
        return [t.strip() for t in self.tech_stack.split(',') if t.strip()]

    @property
    def whatsapp_url(self):
        msg = self.whatsapp_inquiry_text or f"Hello Maurya Technical, I want to know more about {self.title}"
        return _build_whatsapp_url('918887839689', msg)

    def __str__(self):
        return self.title


class OfferLetterAchievement(models.Model):
    """Backend table for Student Offer Letter Achievements slider."""

    name = models.CharField(max_length=150, verbose_name='Name', help_text="Student full name")
    technology = models.CharField(
        max_length=150,
        default='Python Full Stack',
        verbose_name='Technology',
        help_text="e.g. Python Full Stack, Django, MERN Stack, CAD/CAM"
    )
    college_name = models.CharField(
        max_length=200,
        blank=True,
        default='',
        verbose_name='College Name',
        help_text="Student's college or institute name"
    )
    photo = models.FileField(
        upload_to='offer_letter_photos/',
        blank=True,
        null=True,
        help_text="Upload offer letter photo directly"
    )
    image_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Or static path / external image URL"
    )
    display_order = models.PositiveIntegerField(
        default=1,
        help_text="Lower number appears first in the slider"
    )
    show_on_home = models.BooleanField(
        default=True,
        help_text="Show in Home Page 'Offer Letter Achievements' slider"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', '-created_at', 'id']
        verbose_name = 'Offer Letter Achievement'
        verbose_name_plural = 'Offer Letter Achievements'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/placement_annu_singh.webp')

    def __str__(self):
        return f"{self.name} - {self.technology} ({self.college_name or 'N/A'})"


class HeroHighlightPhoto(models.Model):
    """Backend table for floating student/training collage photos in the Home Hero right section."""

    title = models.CharField(max_length=120, help_text="Short caption shown on hover (e.g. Live Coding Batch)")
    caption = models.CharField(max_length=220, blank=True, default='', help_text="Optional lightbox caption")
    photo = models.FileField(
        upload_to='hero_highlights/',
        blank=True,
        null=True,
        help_text="Upload student/training photo directly from admin panel"
    )
    image_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Or static path / external URL (used if no photo uploaded)"
    )
    display_order = models.PositiveIntegerField(
        default=1,
        help_text="Lower numbers appear first (up to 5 active photos show in hero collage)"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Hero Student Photo'
        verbose_name_plural = 'Hero Student Photos (Right Collage)'

    @property
    def photo_src(self):
        return _resolve_photo_src(self.photo, self.image_url, '/static/images/campus_team_meeting.webp')

    def __str__(self):
        return f"{self.title} (Order {self.display_order})"


class StoredMediaFile(models.Model):
    """Persistent database-backed copy of uploaded media files for stateless/serverless environments."""

    name = models.CharField(max_length=500, unique=True, db_index=True)
    content_type = models.CharField(max_length=120, blank=True, default='')
    size = models.PositiveIntegerField(default=0)
    data = models.BinaryField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Stored Media File'
        verbose_name_plural = 'Stored Media Files'

    def __str__(self):
        return f"{self.name} ({self.size} bytes)"


def _generate_unique_slug(model_cls, title_text, instance_pk=None, fallback_prefix='item', max_length=200):
    """Generate a unique slug for a model instance from its title/name."""
    base = slugify(title_text or '')[: max_length - 20]
    if not base:
        base = f"{fallback_prefix}-{int(timezone.now().timestamp())}"
    candidate = base
    counter = 1
    while model_cls.objects.filter(slug=candidate).exclude(pk=instance_pk).exists():
        suffix = f"-{counter}"
        candidate = f"{base[: max_length - len(suffix)]}{suffix}"
        counter += 1
    return candidate


class TestSubject(models.Model):
    """Technical subject / topic group (e.g. HTML, CSS, JavaScript) managed in Django Admin."""

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    icon_class = models.CharField(
        max_length=60,
        default='fas fa-code',
        help_text="FontAwesome icon class e.g. fab fa-html5, fab fa-css3-alt, fab fa-js",
    )
    badge_color = models.CharField(
        max_length=30,
        default='#A81B1B',
        help_text="Hex accent color e.g. #E34F26, #1572B6, #F7DF1E",
    )
    description = models.TextField(blank=True, default='')
    topics = models.TextField(
        blank=True,
        default='',
        help_text="Key topics covered (one per line or comma-separated)",
    )
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = 'Test Subject'
        verbose_name_plural = 'Test Subjects'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(TestSubject, self.name, self.pk, fallback_prefix='subject', max_length=140)
        super().save(*args, **kwargs)

    @property
    def topics_list(self):
        if not self.topics:
            return []
        parts = []
        for line in self.topics.splitlines():
            for chunk in line.split(','):
                item = chunk.strip()
                if item:
                    parts.append(item)
        return parts

    def __str__(self):
        return self.name


class TestCategory(models.Model):
    """Dynamic examination category managed through Django Admin."""

    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    icon_class = models.CharField(
        max_length=60,
        default='fas fa-laptop-code',
        help_text="FontAwesome icon class e.g. fab fa-python, fas fa-code, fas fa-database",
    )
    description = models.TextField(blank=True, default='')
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = 'Test Category'
        verbose_name_plural = 'Test Categories'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(TestCategory, self.name, self.pk, fallback_prefix='category', max_length=170)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Test(models.Model):
    """Examination / skill assessment configured in Django Admin."""

    category = models.ForeignKey(
        TestCategory,
        on_delete=models.CASCADE,
        related_name='tests',
    )
    subjects = models.ManyToManyField(
        TestSubject,
        blank=True,
        related_name='tests',
        help_text="Subjects covered in this test (e.g. HTML, CSS, JavaScript)",
    )
    title = models.CharField(max_length=220, help_text="Test / Vacancy Title")
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    short_description = models.TextField(help_text="Brief overview displayed on the test card")
    instructions = models.TextField(
        blank=True,
        default=(
            "Read every question carefully before selecting or entering your answer.\n"
            "Do not refresh or close the browser tab while the countdown timer is running.\n"
            "Your test will automatically submit when the timer reaches 00:00.\n"
            "Click 'Submit Test' once you have reviewed all questions."
        ),
        help_text="One instruction per line shown to the student before starting",
    )
    eligibility = models.CharField(
        max_length=250,
        blank=True,
        default='',
        help_text="Optional eligibility criteria e.g. B.Tech / Polytechnic / BCA / Fresher",
    )
    duration_minutes = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(1), MaxValueValidator(360)],
        help_text="Total test duration in minutes",
    )
    passing_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('40.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        help_text="Minimum percentage required to pass",
    )
    enable_negative_marking = models.BooleanField(default=False)
    negative_marks_per_wrong = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.25'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Default marks deducted per wrong answer when negative marking is enabled",
    )
    allow_multiple_attempts = models.BooleanField(
        default=False,
        help_text="Allow students to retake this test after completing an attempt",
    )
    shuffle_questions = models.BooleanField(
        default=False,
        help_text="Randomize question order for each attempt",
    )
    show_result_details = models.BooleanField(
        default=True,
        help_text="Show question-by-question answers and explanations after submission",
    )
    show_on_home = models.BooleanField(
        default=True,
        help_text="Show this active & published test in the Homepage 'Online Skill Test & Assessment' section",
    )
    is_published = models.BooleanField(
        default=False,
        help_text="Only published and active tests appear on the TEST page",
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', '-created_at']
        verbose_name = 'Test'
        verbose_name_plural = 'Tests'

    def clean(self):
        super().clean()
        if self.duration_minutes is not None and self.duration_minutes < 1:
            raise ValidationError({'duration_minutes': 'Duration must be at least 1 minute.'})
        if self.negative_marks_per_wrong is not None and self.negative_marks_per_wrong < 0:
            raise ValidationError({'negative_marks_per_wrong': 'Negative marks cannot be negative.'})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(Test, self.title, self.pk, fallback_prefix='test', max_length=240)
        super().save(*args, **kwargs)

    @property
    def total_questions_count(self):
        if hasattr(self, 'annotated_total_questions') and self.annotated_total_questions is not None:
            return self.annotated_total_questions
        return self.questions.filter(is_active=True).count()

    @property
    def total_marks_value(self):
        if hasattr(self, 'annotated_total_marks') and self.annotated_total_marks is not None:
            return self.annotated_total_marks
        agg = self.questions.filter(is_active=True).aggregate(total=models.Sum('marks'))
        return agg['total'] or Decimal('0.00')

    @property
    def instructions_list(self):
        return _split_non_empty_lines(self.instructions)

    def __str__(self):
        return f"{self.title} ({self.category.name})"


class Question(models.Model):
    """Question belonging to a Test with support for MCQ, True/False, Text, and Coding."""

    QUESTION_TYPE_CHOICES = (
        ('mcq', 'Multiple Choice Question (MCQ)'),
        ('true_false', 'True / False'),
        ('text', 'Text-Based Question'),
        ('coding', 'Coding Question'),
    )

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    subject = models.ForeignKey(
        TestSubject,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='questions',
        help_text="Subject e.g. HTML, CSS, JavaScript",
    )
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE_CHOICES, default='mcq')
    question_text = models.TextField()
    question_image = models.FileField(
        upload_to='test_question_images/',
        blank=True,
        null=True,
        help_text="Optional diagram or screenshot displayed with this question",
    )
    code_snippet = models.TextField(
        blank=True,
        default='',
        help_text="Optional code snippet or starter template shown for coding/technical questions",
    )
    marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal('1.00'),
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    negative_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Optional per-question negative marks override (leave blank to use test default)",
    )
    expected_answer = models.TextField(
        blank=True,
        default='',
        help_text="Expected answer for Text/Coding questions (separate multiple valid answers with ||)",
    )
    case_sensitive = models.BooleanField(
        default=False,
        help_text="For Text-Based questions: require exact uppercase/lowercase match",
    )
    explanation = models.TextField(
        blank=True,
        default='',
        help_text="Explanation shown to student only after test submission",
    )
    order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Question'
        verbose_name_plural = 'Questions'

    def get_effective_negative_marks(self):
        if not self.test.enable_negative_marking:
            return Decimal('0.00')
        if self.negative_marks is not None:
            return self.negative_marks
        return self.test.negative_marks_per_wrong or Decimal('0.00')

    @staticmethod
    def _normalize_code(text):
        lines = (text or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
        cleaned = [line.rstrip() for line in lines]
        while cleaned and not cleaned[0].strip():
            cleaned.pop(0)
        while cleaned and not cleaned[-1].strip():
            cleaned.pop()
        return '\n'.join(cleaned)

    def evaluate_text_answer(self, submitted_text):
        """Verify text or coding answer on the server against expected_answer or correct options."""
        raw = (submitted_text or '').strip()
        if not raw:
            return False

        candidates = []
        if self.expected_answer:
            candidates.extend(part for part in self.expected_answer.split('||') if part.strip())
        for opt in self.options.filter(is_correct=True):
            if opt.option_text.strip():
                candidates.append(opt.option_text)

        if not candidates:
            return False

        if self.question_type == 'coding':
            norm_sub = self._normalize_code(raw)
            return any(norm_sub == self._normalize_code(cand) for cand in candidates)

        if self.case_sensitive:
            return any(raw == cand.strip() for cand in candidates)
        norm_sub = ' '.join(raw.lower().split())
        return any(norm_sub == ' '.join(cand.strip().lower().split()) for cand in candidates)

    def __str__(self):
        preview = (self.question_text or '').strip().splitlines()[0][:65]
        return f"Q{self.order} [{self.get_question_type_display()}] - {preview}"


class AnswerOption(models.Model):
    """Answer choice for MCQ or True/False questions."""

    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    option_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Answer Option'
        verbose_name_plural = 'Answer Options'

    def __str__(self):
        mark = "✓" if self.is_correct else "○"
        return f"{mark} {self.option_text[:60]}"


class StudentProfile(models.Model):
    """Stores student registration details collected before starting an Online Skill Test."""

    registration = models.ForeignKey(
        Registration,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='skill_test_profiles',
    )
    full_name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150)
    college_name = models.CharField(max_length=250)
    university_name = models.CharField(max_length=250)
    course_branch = models.CharField(max_length=150)
    year_semester = models.CharField(max_length=80)
    email = models.EmailField(db_index=True)
    mobile_number = models.CharField(max_length=15, db_index=True)
    session_key = models.CharField(max_length=64, blank=True, default='', db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Skill Test Student'
        verbose_name_plural = 'Skill Test Students'

    def __str__(self):
        return f"{self.full_name} ({self.college_name} - {self.mobile_number})"


class TestAttempt(models.Model):
    """Tracks an individual student's timed examination attempt."""

    STATUS_CHOICES = (
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('expired', 'Expired / Auto-Submitted'),
    )

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    student_profile = models.ForeignKey(
        StudentProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='test_attempts',
    )
    student = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name='test_attempts',
        null=True,
        blank=True,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='test_attempts',
        null=True,
        blank=True,
    )
    student_name = models.CharField(max_length=150)
    student_email = models.EmailField(blank=True, default='')
    attempt_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    question_order = models.JSONField(default=list, blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']
        verbose_name = 'Test Attempt'
        verbose_name_plural = 'Test Attempts'

    def clean(self):
        super().clean()
        if not self.student_id and not self.user_id and not self.student_profile_id:
            raise ValidationError("A test attempt must be linked to an authenticated student, student profile, or user.")
        if self.started_at and self.expires_at and self.expires_at < self.started_at:
            raise ValidationError({'expires_at': 'Expiry time cannot be earlier than start time.'})

    def save(self, *args, **kwargs):
        if not self.expires_at and self.test_id:
            base_time = self.started_at or timezone.now()
            self.expires_at = base_time + timedelta(minutes=self.test.duration_minutes)
        super().save(*args, **kwargs)

    @property
    def remaining_seconds(self):
        if self.status != 'in_progress':
            return 0
        diff = int((self.expires_at - timezone.now()).total_seconds())
        return max(0, diff)

    def __str__(self):
        return f"{self.student_name} - {self.test.title} ({self.get_status_display()})"


class StudentAnswer(models.Model):
    """Stores an answer submitted by a student for a specific question in an attempt."""

    attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='student_answers')
    selected_option = models.ForeignKey(
        AnswerOption,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='selected_in_answers',
    )
    text_answer = models.TextField(blank=True, default='')
    is_attempted = models.BooleanField(default=False)
    is_correct = models.BooleanField(default=False)
    marks_awarded = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal('0.00'))
    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('attempt', 'question')
        ordering = ['question__order', 'id']
        verbose_name = 'Student Answer'
        verbose_name_plural = 'Student Answers'

    def clean(self):
        super().clean()
        if self.attempt_id and self.question_id and self.question.test_id != self.attempt.test_id:
            raise ValidationError("Question does not belong to the attempt's test.")
        if self.selected_option_id and self.question_id and self.selected_option.question_id != self.question_id:
            raise ValidationError("Selected option does not belong to the specified question.")

    def __str__(self):
        state = "Correct" if self.is_correct else ("Wrong" if self.is_attempted else "Unattempted")
        return f"{self.attempt.student_name} | Q{self.question.order} ({state})"


class TestResult(models.Model):
    """Verified server-calculated result summary for a submitted test attempt."""

    attempt = models.OneToOneField(TestAttempt, on_delete=models.CASCADE, related_name='result')
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='results')
    student_profile = models.ForeignKey(
        StudentProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='test_results',
    )
    student = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name='test_results',
        null=True,
        blank=True,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='test_results',
        null=True,
        blank=True,
    )
    student_name = models.CharField(max_length=150)
    student_email = models.EmailField(blank=True, default='')
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    wrong_answers = models.PositiveIntegerField(default=0)
    unattempted_questions = models.PositiveIntegerField(default=0)
    total_marks = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    obtained_marks = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    negative_marks_deducted = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    percentage = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('0.00'))
    passed = models.BooleanField(default=False)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Test Result'
        verbose_name_plural = 'Test Results'

    @property
    def status_label(self):
        return 'PASS' if self.passed else 'FAIL'

    def __str__(self):
        return f"{self.student_name} - {self.test.title} ({self.obtained_marks}/{self.total_marks} - {self.status_label})"


class SkillTestCertificate(models.Model):
    """Verified Online Skill Test Certificate issued automatically ONLY when a student passes."""

    result = models.OneToOneField(TestResult, on_delete=models.CASCADE, related_name='skill_certificate')
    student_profile = models.ForeignKey(
        StudentProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='skill_certificates',
    )
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='skill_certificates')
    certificate_id = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        blank=True,
        help_text="Unique verification ID e.g. MT-TEST-2026-1001",
    )
    student_name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150, blank=True, default='')
    college_name = models.CharField(max_length=250, blank=True, default='')
    university_name = models.CharField(max_length=250, blank=True, default='')
    course_branch = models.CharField(max_length=150, blank=True, default='')
    test_name = models.CharField(max_length=220)
    obtained_marks = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    total_marks = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    obtained_percentage = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('0.00'))
    result_status = models.CharField(max_length=20, default='PASS')
    issue_date = models.DateField(default=timezone.localdate)
    pdf_file = models.FileField(upload_to='skill_test_certificates/', blank=True, null=True)
    is_valid = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Skill Test Certificate'
        verbose_name_plural = 'Skill Test Certificates'

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            import re
            yr = self.issue_date.year if self.issue_date else timezone.localdate().year
            prefix = f"MT-TEST-{yr}-"
            max_num = 1000
            for existing_id in SkillTestCertificate.objects.filter(
                certificate_id__startswith=prefix
            ).values_list('certificate_id', flat=True):
                match = re.search(r'MT-TEST-\d{4}-(\d+)', existing_id)
                if match:
                    try:
                        val = int(match.group(1))
                        if val > max_num:
                            max_num = val
                    except ValueError:
                        pass
            self.certificate_id = f"MT-TEST-{yr}-{max_num + 1}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_id} - {self.student_name} ({self.obtained_percentage}%)"


