from datetime import date, timedelta
from django.contrib import admin, messages
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.core.files.base import ContentFile
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html
from .models import (
    TrainingCourse, Placement, TeamMember, ManagingDirector, Branch, 
    Certificate, Registration, ContactMessage, BlogPost,
    Faculty, FacultyAttendance, StudentAttendance, SalarySlip, PopUpLead,
    BreakingNews, EngineeringNote, PendingRegistration
)
from .certificate_generator import generate_maurya_certificate_pdf


# -------------------------------------------------------------
# HELPER: ISSUE OR GENERATE CERTIFICATE FOR A REGISTRATION
# -------------------------------------------------------------
def issue_certificate_for_registration(registration):
    """
    Creates or updates a Certificate record for a Registration instance,
    and generates the official Maurya Technical Certificate PDF.
    """
    today = date.today()
    course_title = registration.assigned_course or registration.course_interested or "Python & Django Full Stack"
    father_title = registration.father_name or ""
    start_dt = registration.start_date or (today - timedelta(days=45))
    end_dt = registration.end_date or today

    # Check if student already has a certificate linked
    cert = registration.certificates.first()
    if not cert:
        duration = "45 DAYS"
        if registration.training_type and "6 Month" in registration.training_type:
            duration = "6 MONTHS"
        elif registration.training_type and "3 Month" in registration.training_type:
            duration = "3 MONTHS"
            
        # Auto-generate sequential MT-2026-XXXX format
        import re
        year = today.year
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
        cert_no = f"MT-{year}-{max_num + 1}"

        cert = Certificate.objects.create(
            student=registration,
            serial_no=f"26{registration.id:03d}",
            certificate_number=cert_no,
            student_name=registration.full_name,
            father_name=father_title,
            course_name=course_title,
            training_duration=duration,
            start_date=start_dt,
            end_date=end_dt,
            issue_date=today,
            grade="A+",
            is_completed=True,
            is_valid=True
        )
    else:
        cert.is_completed = True
        cert.is_valid = True
        cert.student_name = registration.full_name
        cert.course_name = course_title
        if father_title:
            cert.father_name = father_title
        if registration.start_date:
            cert.start_date = registration.start_date
        if registration.end_date:
            cert.end_date = registration.end_date
        cert.save()

    # Generate PDF file and save to cert.pdf_file
    try:
        buffer = generate_maurya_certificate_pdf(cert)
        filename = f"Certificate_{cert.certificate_number.replace('/', '_')}.pdf"
        cert.pdf_file.save(filename, ContentFile(buffer.getvalue()), save=True)
    except Exception as e:
        print(f"Error generating certificate PDF: {e}")
        
    return cert

# -------------------------------------------------------------
# STRICT SUPERUSER-ONLY ADMIN ACCESS SECURITY
# -------------------------------------------------------------
# Customize admin.site has_permission so only active superusers can access
def strict_superuser_has_permission(request):
    return request.user.is_active and request.user.is_superuser

admin.site.has_permission = strict_superuser_has_permission
admin.site.site_header = "Maurya Technical Executive Administration"
admin.site.site_title = "Maurya Technical Admin"
admin.site.index_title = "Executive Management Console"

# Custom ordered app list to put crucial items on top
original_get_app_list = admin.site.get_app_list

def custom_priority_get_app_list(request, app_label=None):
    app_list = original_get_app_list(request, app_label=app_label)
    
    # Priority order for core models
    priority_order = [
        'Registration',      # 1. Enrolled Students
        'StudentAttendance', # 2. Daily Student Punch-In/Out Attendance
        'Certificate',       # 3. Certificates
        'TrainingCourse',    # 4. Courses & Trainings
        'ContactMessage',    # 5. Inquiries & Leads
        'PopUpLead',        # 5. Website Leads
        'Faculty',          # 6. Faculty
        'FacultyAttendance',# 7. Faculty Attendance
        'SalarySlip',       # 8. Salary Slips
        'Placement',        # 9. Placements
        'BlogPost',         # 10. Blog & News
        'BreakingNews',     # 11. Breaking News
        'EngineeringNote',  # 12. Engineering Notes
        'Branch',           # 13. City Branches
        'ManagingDirector', # 14. Managing Director (MD)
        'TeamMember',       # 15. Team Members
    ]
    
    for app in app_list:
        if app['app_label'] == 'core':
            app['models'].sort(
                key=lambda m: priority_order.index(m['object_name']) if m['object_name'] in priority_order else 99
            )
    return app_list

admin.site.get_app_list = custom_priority_get_app_list

@admin.register(TrainingCourse)
class TrainingCourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'duration', 'is_featured', 'is_active', 'created_at')
    list_filter = ('category', 'duration', 'is_featured', 'is_active')
    search_fields = ('title', 'category', 'features')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Placement)
class PlacementAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'company_name', 'designation', 'package', 'placed_year')
    list_filter = ('company_name', 'placed_year')
    search_fields = ('student_name', 'company_name', 'designation')


def _render_admin_photo_preview(src, alt_text):
    return format_html(
        '<img src="{}" alt="{}" style="width:42px; height:42px; object-fit:cover; object-position:top; border-radius:8px; border:1px solid #E2E8F0;" />',
        src, alt_text
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = (
        'photo_preview', 'name', 'role', 'qualification',
        'organization', 'display_order', 'show_on_home', 'is_active'
    )
    list_display_links = ('photo_preview', 'name')
    list_editable = ('display_order', 'show_on_home', 'is_active')
    list_filter = ('show_on_home', 'is_active', 'role')
    search_fields = ('name', 'role', 'qualification', 'organization', 'tech_stack', 'phone', 'email')
    ordering = ('display_order', 'id')
    fieldsets = (
        ('Card Display Details (Meet Our Team)', {
            'fields': (
                ('name', 'role'),
                ('qualification', 'organization'),
                ('display_order', 'show_on_home', 'is_active'),
            )
        }),
        ('Profile Photo', {
            'fields': ('photo', 'image_url'),
            'description': 'Upload a photo directly OR provide a static/external image URL.'
        }),
        ('Additional Profile & Contact Info', {
            'fields': ('tech_stack', 'bio', ('phone', 'email')),
            'classes': ('collapse',),
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.name)
    photo_preview.short_description = "Photo"


@admin.register(ManagingDirector)
class ManagingDirectorAdmin(admin.ModelAdmin):
    list_display = (
        'photo_preview', 'name', 'role_badge', 'short_qualification',
        'short_experience', 'whatsapp_number', 'display_order',
        'show_on_home', 'is_active', 'updated_at'
    )
    list_display_links = ('photo_preview', 'name')
    list_editable = ('display_order', 'show_on_home', 'is_active')
    list_filter = ('show_on_home', 'is_active')
    search_fields = (
        'name', 'role_badge', 'organization', 'qualification',
        'experience', 'vision_quote', 'whatsapp_number', 'call_number'
    )
    ordering = ('display_order', 'id')
    fieldsets = (
        ('MD Header & Identity', {
            'fields': (
                ('section_badge', 'section_heading'),
                ('name', 'role_badge'),
                'organization',
                ('display_order', 'show_on_home', 'is_active'),
            )
        }),
        ('Credentials & Role Badges', {
            'fields': (
                ('short_qualification', 'qualification'),
                ('short_experience', 'experience'),
                'role_highlights',
            )
        }),
        ('Vision Quote', {
            'fields': ('vision_quote', 'quote_attribution')
        }),
        ('Profile Photo', {
            'fields': ('photo', 'image_url'),
            'description': 'Upload a photo directly OR provide a static/external image URL.'
        }),
        ('Contact Buttons (WhatsApp & Call)', {
            'fields': (('whatsapp_number', 'call_number'), 'whatsapp_message'),
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.name)
    photo_preview.short_description = "Photo"


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('city', 'branch_name', 'phone', 'is_head_office')
    list_filter = ('is_head_office',)


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = (
        'certificate_number', 'student_name', 'course_name', 
        'training_duration', 'is_completed', 'issue_date', 'is_valid', 'pdf_download_link'
    )
    search_fields = ('certificate_number', 'student_name', 'course_name', 'father_name', 'student__email', 'student__phone')
    list_filter = ('is_completed', 'is_valid', 'course_name', 'issue_date')
    list_editable = ('is_completed', 'is_valid')
    autocomplete_fields = ['student']
    actions = ['regenerate_pdfs_action']
    fieldsets = (
        ('Student Linking & Identification', {
            'fields': ('student', 'serial_no', 'certificate_number')
        }),
        ('Student & Course Details', {
            'fields': ('student_name', 'father_name', 'course_name', 'training_duration')
        }),
        ('Training Dates & Issue Date', {
            'fields': ('start_date', 'end_date', 'issue_date', 'grade')
        }),
        ('Status & Completion', {
            'fields': ('is_completed', 'is_valid', 'pdf_file')
        }),
    )

    def pdf_download_link(self, obj):
        if obj.is_completed:
            url = reverse('download_certificate_pdf', args=[obj.id])
            return format_html(
                '<a href="{}" target="_blank" style="background:#DC2626; color:#ffffff; padding:4px 10px; border-radius:6px; font-size:0.75rem; font-weight:700; text-decoration:none; display:inline-flex; align-items:center; gap:4px;">'
                '<i class="fas fa-file-pdf"></i> Download PDF</a>',
                url
            )
        return format_html('<span style="color:#94A3B8; font-size:0.75rem;">Training Ongoing</span>')
    pdf_download_link.short_description = "Certificate PDF"

    @admin.action(description="🔄 Re-generate Selected Certificate PDFs")
    def regenerate_pdfs_action(self, request, queryset):
        count = 0
        for cert in queryset:
            buffer = generate_maurya_certificate_pdf(cert)
            filename = f"Certificate_{cert.certificate_number.replace('/', '_')}.pdf"
            cert.pdf_file.save(filename, ContentFile(buffer.getvalue()), save=True)
            count += 1
        self.message_user(request, f"🔄 Successfully re-generated PDF for {count} certificate(s)!", messages.SUCCESS)


class CertificateInline(admin.StackedInline):
    model = Certificate
    extra = 0
    fields = (
        ('certificate_number', 'serial_no'),
        ('student_name', 'father_name'),
        ('course_name', 'training_duration'),
        ('start_date', 'end_date', 'issue_date', 'grade'),
        ('is_completed', 'is_valid', 'pdf_file')
    )
    show_change_link = True


class StudentAttendanceInline(admin.TabularInline):
    model = StudentAttendance
    extra = 0
    fields = ('date', 'punch_in', 'punch_out', 'status', 'ip_address', 'remarks')
    ordering = ('-date',)
    show_change_link = True


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 'email', 'phone',
        'is_email_verified', 'is_phone_verified', 'is_active',
        'assigned_course_display', 'batch_display', 'attendance_badge',
        'training_status_badge', 'certificate_badge', 'created_at'
    )
    list_filter = ('is_email_verified', 'is_phone_verified', 'is_active', 'training_status', 'training_type', 'created_at')
    search_fields = ('full_name', 'email', 'phone', 'college', 'course_interested', 'assigned_course', 'batch_name')
    actions = ['generate_certificates_bulk_action']
    inlines = [CertificateInline, StudentAttendanceInline]
    
    fieldsets = (
        ('1. Student Personal & Contact Details', {
            'fields': (
                ('full_name', 'father_name'),
                ('email', 'phone', 'whatsapp_number'),
                ('dob', 'city', 'photo'),
                ('is_email_verified', 'is_phone_verified', 'is_active'),
            )
        }),
        ('2. Academic Background', {
            'fields': (
                ('college', 'branch', 'year_of_study'),
                ('course_interested', 'training_type'),
            )
        }),
        ('3. 🎯 Administration Training & Batch Assignment (Edit & Assign Here)', {
            'fields': (
                ('assigned_course', 'training_status'),
                ('batch_name', 'batch_timing'),
                ('attendance_percentage', 'start_date', 'end_date'),
            ),
            'description': 'Assign the final Course, Batch Name, Daily Class Timing, and Lab Attendance % for this student. Any Certificate generated will use these exact details!'
        }),
    )

    def assigned_course_display(self, obj):
        course = obj.assigned_course or obj.course_interested or "General Training"
        return format_html('<strong style="color: #0F172A;">{}</strong>', course)
    assigned_course_display.short_description = "Course"

    def batch_display(self, obj):
        batch = obj.batch_name or "Batch A"
        timing = obj.batch_timing or "10:00 AM - 12:00 PM"
        return format_html(
            '<div style="font-size:0.8rem;">'
            '<span style="font-weight:700; color:#2563EB;">{}</span><br>'
            '<small style="color:#64748B;"><i class="fas fa-clock"></i> {}</small>'
            '</div>',
            batch, timing
        )
    batch_display.short_description = "Batch & Timing"

    def attendance_badge(self, obj):
        att = obj.attendance_percentage if obj.attendance_percentage is not None else 85
        color = "#10B981" if att >= 75 else ("#F59E0B" if att >= 60 else "#EF4444")
        bg = "#ECFDF5" if att >= 75 else ("#FFFBEB" if att >= 60 else "#FEF2F2")
        return format_html(
            '<span style="background:{}; color:{}; font-weight:800; padding:3px 8px; border-radius:6px; font-size:0.75rem;">{}%</span>',
            bg, color, att
        )
    attendance_badge.short_description = "Attendance"

    def training_status_badge(self, obj):
        if obj.training_status == 'completed':
            return format_html('<span style="background:#ECFDF5; color:#059669; font-weight:700; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Completed</span>')
        elif obj.training_status == 'pending':
            return format_html('<span style="background:#FEF2F2; color:#DC2626; font-weight:700; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Pending</span>')
        return format_html('<span style="background:#EFF6FF; color:#2563EB; font-weight:700; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Ongoing</span>')
    training_status_badge.short_description = "Status"

    def certificate_badge(self, obj):
        cert = obj.certificates.first()
        if cert and cert.is_completed:
            download_url = reverse('download_certificate_pdf', args=[cert.id])
            cert_edit_url = reverse('admin:core_certificate_change', args=[cert.id])
            return format_html(
                '<div style="display:flex; align-items:center; gap:6px;">'
                '<a href="{}" style="background:#ECFDF5; color:#059669; border:1px solid #A7F3D0; font-weight:700; padding:3px 8px; border-radius:6px; font-size:0.75rem; text-decoration:none;" title="Certificate Issued">'
                '✓ {}</a>'
                '<a href="{}" target="_blank" style="background:#DC2626; color:#ffffff; padding:4px 9px; border-radius:6px; font-size:0.75rem; font-weight:700; text-decoration:none; display:inline-flex; align-items:center; gap:4px;" title="Download PDF">'
                '<i class="fas fa-file-pdf"></i> PDF</a>'
                '</div>',
                cert_edit_url, cert.certificate_number, download_url
            )
        else:
            gen_url = reverse('admin:generate_student_cert', args=[obj.id])
            return format_html(
                '<a href="{}" style="background:#2563EB; color:#ffffff; padding:4px 10px; border-radius:6px; font-size:0.75rem; font-weight:700; text-decoration:none; display:inline-flex; align-items:center; gap:4px;" title="Generate Certificate for this student">'
                '<i class="fas fa-award"></i> Generate</a>',
                gen_url
            )
    certificate_badge.short_description = "Certificate Action"

    @admin.action(description="🎓 Generate & Issue Certificates (PDF)")
    def generate_certificates_bulk_action(self, request, queryset):
        issued_count = 0
        for reg in queryset:
            issue_certificate_for_registration(reg)
            issued_count += 1
        self.message_user(
            request,
            f"✅ Success! Generated & issued official certificates for {issued_count} student(s). You can now view or download their PDFs.",
            messages.SUCCESS
        )

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:reg_id>/generate-certificate/',
                self.admin_site.admin_view(self.generate_single_certificate_view),
                name='generate_student_cert'
            ),
        ]
        return custom_urls + urls

    def generate_single_certificate_view(self, request, reg_id):
        reg = get_object_or_404(Registration, id=reg_id)
        cert = issue_certificate_for_registration(reg)
        self.message_user(
            request,
            f"🎓 Certificate {cert.certificate_number} successfully generated & issued for {reg.full_name}!",
            messages.SUCCESS
        )
        return HttpResponseRedirect(reverse('admin:core_registration_changelist'))


@admin.register(PendingRegistration)
class PendingRegistrationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'is_email_verified', 'is_phone_verified', 'email_otp_attempts', 'expires_at', 'created_at')
    list_filter = ('is_email_verified', 'is_phone_verified', 'created_at')
    search_fields = ('full_name', 'email', 'phone')
    readonly_fields = ('token', 'email_otp_hash', 'phone_otp_hash', 'password_hash', 'created_at', 'updated_at')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'subject', 'created_at')
    search_fields = ('name', 'email', 'phone', 'subject')


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('faculty_id', 'name', 'designation', 'department', 'phone', 'joining_date', 'monthly_salary', 'is_active')
    search_fields = ('faculty_id', 'name', 'phone', 'email', 'department')
    list_filter = ('department', 'is_active', 'joining_date')


@admin.register(FacultyAttendance)
class FacultyAttendanceAdmin(admin.ModelAdmin):
    list_display = ('faculty', 'date', 'status', 'check_in', 'check_out')
    list_filter = ('status', 'date')
    search_fields = ('faculty__name', 'faculty__faculty_id')


@admin.register(StudentAttendance)
class StudentAttendanceAdmin(admin.ModelAdmin):
    list_display = (
        'student', 'student_phone', 'date', 
        'punch_in_display', 'punch_out_display', 'hours_spent_display', 
        'status_badge', 'ip_address'
    )
    list_filter = ('date', 'status', 'student__course_interested', 'student__batch_name')
    search_fields = ('student__full_name', 'student__email', 'student__phone', 'remarks')
    date_hierarchy = 'date'
    autocomplete_fields = ['student']

    def student_phone(self, obj):
        return obj.student.phone or "-"
    student_phone.short_description = "Phone"

    def punch_in_display(self, obj):
        if obj.punch_in:
            return format_html('<span style="color:#059669; font-weight:700;"><i class="fas fa-sign-in-alt"></i> {}</span>', obj.punch_in.strftime('%I:%M %p'))
        return "-"
    punch_in_display.short_description = "Punch In"

    def punch_out_display(self, obj):
        if obj.punch_out:
            return format_html('<span style="color:#DC2626; font-weight:700;"><i class="fas fa-sign-out-alt"></i> {}</span>', obj.punch_out.strftime('%I:%M %p'))
        return format_html('<span style="color:#F59E0B; font-weight:600;">In Lab</span>')
    punch_out_display.short_description = "Punch Out"

    def hours_spent_display(self, obj):
        return format_html('<strong>{}</strong>', obj.hours_spent)
    hours_spent_display.short_description = "Duration"

    def status_badge(self, obj):
        if obj.status == 'present':
            return format_html('<span style="background:#ECFDF5; color:#059669; font-weight:800; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Present</span>')
        elif obj.status == 'late':
            return format_html('<span style="background:#FFFBEB; color:#D97706; font-weight:800; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Late</span>')
        elif obj.status == 'half_day':
            return format_html('<span style="background:#EFF6FF; color:#2563EB; font-weight:800; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Half Day</span>')
        return format_html('<span style="background:#FEF2F2; color:#DC2626; font-weight:800; padding:3px 8px; border-radius:6px; font-size:0.75rem;">Absent</span>')
    status_badge.short_description = "Status"


@admin.register(SalarySlip)
class SalarySlipAdmin(admin.ModelAdmin):
    list_display = ('faculty', 'month_year', 'net_salary', 'pay_date', 'payment_mode', 'status')
    list_filter = ('status', 'month_year')
    search_fields = ('faculty__name', 'faculty__faculty_id', 'transaction_id')


@admin.register(PopUpLead)
class PopUpLeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'lead_type', 'branch_or_stream', 'college_or_city', 'status', 'created_at')
    list_filter = ('lead_type', 'status', 'created_at')
    search_fields = ('name', 'phone', 'email', 'branch_or_stream', 'college_or_city')


@admin.register(BreakingNews)
class BreakingNewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'badge_text', 'is_breaking', 'is_pinned', 'is_active', 'published_date', 'views_count')
    list_filter = ('category', 'is_breaking', 'is_pinned', 'is_active', 'published_date')
    search_fields = ('title', 'short_description', 'full_content', 'author_or_source')
    list_editable = ('is_breaking', 'is_pinned', 'is_active')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_date'
    fieldsets = (
        ('Breaking News Headline & Category', {
            'fields': ('title', 'slug', 'category', 'badge_text', 'badge_color', 'is_breaking', 'is_pinned', 'is_active')
        }),
        ('Content & Descriptions', {
            'fields': ('short_description', 'full_content', 'author_or_source')
        }),
        ('Links, Files & Media', {
            'fields': ('official_link', 'official_link_label', 'attachment_file', 'image', 'image_url')
        }),
        ('Publication & Metrics', {
            'fields': ('published_date', 'views_count')
        }),
    )


@admin.register(EngineeringNote)
class EngineeringNoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject_code', 'course', 'branch', 'year', 'semester', 'is_handwritten', 'has_pyq', 'downloads_count', 'is_active')
    list_filter = ('course', 'branch', 'year', 'semester', 'is_active', 'is_handwritten')
    search_fields = ('title', 'subject_code', 'hindi_title', 'description')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'hindi_title', 'subject_code', 'course', 'branch', 'year', 'semester')
        }),
        ('Note Details & Syllabus', {
            'fields': ('description', 'total_pages', 'file_size', 'is_handwritten', 'has_pyq', 'is_active')
        }),
        ('PDF Document', {
            'fields': ('pdf_file', 'external_pdf_url', 'downloads_count')
        }),
    )



