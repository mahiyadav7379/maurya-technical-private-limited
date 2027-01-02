import csv
from datetime import date, timedelta
from django.contrib import admin, messages
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.base import ContentFile
from django.db.models import Count, Sum, Q
from django.forms.models import BaseInlineFormSet
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import (
    TrainingCourse, Placement, OfferLetterAchievement, TeamMember, Director, ManagingDirector,
    AdditionalDirector, HRHead, GalleryAlbum, GalleryPhoto, CampusPhoto,
    HeroHighlightPhoto, JobFairPhoto, DevelopedProject, Branch,
    Certificate, Registration, ContactMessage, BlogPost,
    Faculty, FacultyAttendance, StudentAttendance, SalarySlip, PopUpLead,
    BreakingNews, EngineeringNote, PendingRegistration,
    TestCategory, TestSubject, Test, Question, AnswerOption, StudentProfile, TestAttempt, StudentAnswer, TestResult, SkillTestCertificate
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
        'Registration',       # 1. Enrolled Students
        'StudentAttendance',  # 2. Daily Student Punch-In/Out Attendance
        'Certificate',        # 3. Certificates
        'TrainingCourse',     # 4. Courses & Trainings
        'ContactMessage',     # 5. Inquiries & Leads
        'PopUpLead',          # 6. Website Leads
        'Faculty',            # 7. Faculty
        'FacultyAttendance',  # 8. Faculty Attendance
        'SalarySlip',         # 9. Salary Slips
        'Director',           # 10. Founder & Director
        'ManagingDirector',   # 11. Managing Director (MD)
        'AdditionalDirector', # 12. Additional Director
        'HRHead',             # 13. HR Head
        'TeamMember',         # 14. Team Members
        'GalleryAlbum',       # 15. Gallery Albums & Collections
        'GalleryPhoto',       # 16. Gallery Photos & Celebrations
        'HeroHighlightPhoto', # 17. Hero Student Collage Photos (Right Section)
        'CampusPhoto',        # 18. Campus & Infrastructure Photos
        'JobFairPhoto',       # 18. Job Fair Photos
        'Placement',          # 19. Placed Students & Posters
        'OfferLetterAchievement',  # 20. Offer Letter Achievements
        'DevelopedProject',   # 21. Developed Projects
        'BlogPost',           # 22. Blog & News
        'BreakingNews',       # 23. Breaking News
        'EngineeringNote',    # 24. Engineering Notes
        'TestCategory',       # 25. Online Test Categories
        'TestSubject',        # 26. Online Test Subjects (HTML, CSS, JS)
        'Test',               # 27. Online Tests & Exams
        'Question',           # 28. Test Questions & Options
        'AnswerOption',       # 29. Answer Options
        'StudentProfile',     # 30. Skill Test Registered Students
        'TestResult',         # 31. Student Test Results
        'SkillTestCertificate', # 32. Skill Test Certificates
        'TestAttempt',        # 33. Test Attempts
        'StudentAnswer',      # 34. Student Submitted Answers
        'Branch',             # 35. City Branches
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
    list_display = ('photo_preview', 'title', 'category', 'duration', 'is_featured', 'is_active', 'created_at')
    list_display_links = ('photo_preview', 'title')
    list_filter = ('category', 'duration', 'is_featured', 'is_active')
    search_fields = ('title', 'category', 'features')
    prepopulated_fields = {'slug': ('title',)}

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title)
    photo_preview.short_description = "Photo"


@admin.register(Placement)
class PlacementAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'student_name', 'company_name', 'designation', 'package', 'placed_year', 'display_order', 'show_on_home')
    list_display_links = ('photo_preview', 'student_name')
    list_editable = ('display_order', 'show_on_home')
    list_filter = ('company_name', 'placed_year', 'show_on_home')
    search_fields = ('student_name', 'company_name', 'designation')
    ordering = ('display_order', '-placed_year', '-created_at')

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.student_name)
    photo_preview.short_description = "Poster"


@admin.register(OfferLetterAchievement)
class OfferLetterAchievementAdmin(admin.ModelAdmin):
    list_display = (
        'photo_preview', 'name', 'technology', 'college_name',
        'display_order', 'show_on_home', 'is_active'
    )
    list_display_links = ('photo_preview', 'name')
    list_editable = ('display_order', 'show_on_home', 'is_active')
    list_filter = ('technology', 'show_on_home', 'is_active')
    search_fields = ('name', 'technology', 'college_name')
    ordering = ('display_order', '-created_at', 'id')
    fieldsets = (
        ('Offer Letter Achievement Details', {
            'fields': (
                'name',
                'technology',
                'college_name',
                ('display_order', 'show_on_home', 'is_active'),
            )
        }),
        ('Offer Letter Photo', {
            'fields': ('photo', 'image_url'),
            'description': 'Upload an offer letter photo directly OR provide a static/external image URL.'
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.name)
    photo_preview.short_description = "Photo"


def _render_admin_photo_preview(src, alt_text, size=42):
    return format_html(
        '<img src="{}" alt="{}" style="width:{}px; height:{}px; object-fit:cover; object-position:top; border-radius:8px; border:1px solid #E2E8F0;" />',
        src, alt_text, size, size
    )


def _render_leadership_form_preview(obj):
    if not obj or not obj.pk:
        return "Upload a photo or enter an image URL, then save to preview."
    if obj.photo and getattr(obj.photo, 'name', '') and not obj.has_uploaded_photo:
        return format_html(
            '<div style="display:flex; align-items:center; gap:12px;">'
            '{}'
            '<span style="color:#B45309; font-weight:600; font-size:0.82rem;">'
            'Previously uploaded file ({}) was not found on disk. Re-upload photo below to save it permanently.'
            '</span></div>',
            _render_admin_photo_preview(obj.photo_src, obj.name, size=88),
            obj.photo.name,
        )
    return _render_admin_photo_preview(obj.photo_src, obj.name, size=88)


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


@admin.register(Director)
class DirectorAdmin(admin.ModelAdmin):
    list_display = (
        'photo_preview', 'name', 'role_badge', 'short_qualification',
        'whatsapp_number', 'display_order', 'show_on_home', 'is_active', 'updated_at'
    )
    list_display_links = ('photo_preview', 'name')
    list_editable = ('display_order', 'show_on_home', 'is_active')
    list_filter = ('show_on_home', 'is_active')
    search_fields = (
        'name', 'role_badge', 'organization', 'short_qualification',
        'role_highlights', 'vision_quote', 'strategic_pillars', 'whatsapp_number'
    )
    ordering = ('display_order', 'id')
    readonly_fields = ('photo_form_preview',)
    fieldsets = (
        ('Director Header & Identity', {
            'fields': (
                ('section_badge', 'section_heading'),
                ('name', 'role_badge'),
                'organization',
                ('display_order', 'show_on_home', 'is_active'),
            )
        }),
        ('Credentials & Role Badges', {
            'fields': (
                'short_qualification',
                'role_highlights',
                'strategic_pillars',
            )
        }),
        ('Vision Quote', {
            'fields': ('vision_quote', 'quote_attribution')
        }),
        ('Profile Photo', {
            'fields': ('photo_form_preview', 'photo', 'image_url'),
            'description': 'Upload a photo directly OR provide a static/external image URL.'
        }),
        ('Social & Contact Links', {
            'fields': (('linkedin_url', 'instagram_url'), 'whatsapp_number', 'whatsapp_message'),
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.name)
    photo_preview.short_description = "Photo"

    def photo_form_preview(self, obj):
        return _render_leadership_form_preview(obj)
    photo_form_preview.short_description = "Current Photo Preview"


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
    readonly_fields = ('photo_form_preview',)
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
            'fields': ('photo_form_preview', 'photo', 'image_url'),
            'description': 'Upload a photo directly OR provide a static/external image URL.'
        }),
        ('Contact Buttons (WhatsApp & Call)', {
            'fields': (('whatsapp_number', 'call_number'), 'whatsapp_message'),
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.name)
    photo_preview.short_description = "Photo"

    def photo_form_preview(self, obj):
        return _render_leadership_form_preview(obj)
    photo_form_preview.short_description = "Current Photo Preview"


class _ExecutiveLeadershipAdminBase(admin.ModelAdmin):
    list_display = (
        'photo_preview', 'name', 'role_badge', 'short_qualification',
        'short_designation_or_exp', 'whatsapp_number', 'display_order',
        'show_on_home', 'is_active', 'updated_at'
    )
    list_display_links = ('photo_preview', 'name')
    list_editable = ('display_order', 'show_on_home', 'is_active')
    list_filter = ('show_on_home', 'is_active')
    search_fields = (
        'name', 'role_badge', 'organization', 'qualification',
        'designation_or_exp', 'vision_quote', 'whatsapp_number', 'call_number'
    )
    ordering = ('display_order', 'id')
    readonly_fields = ('photo_form_preview',)
    fieldsets = (
        ('Header & Identity', {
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
                ('short_designation_or_exp', 'designation_or_exp'),
                'role_highlights',
            )
        }),
        ('Vision Quote', {
            'fields': ('vision_quote', 'quote_attribution')
        }),
        ('Profile Photo', {
            'fields': ('photo_form_preview', 'photo', 'image_url'),
            'description': 'Upload a photo directly OR provide a static/external image URL.'
        }),
        ('Contact Buttons (WhatsApp & Call)', {
            'fields': (('whatsapp_number', 'call_number'), 'whatsapp_message'),
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.name)
    photo_preview.short_description = "Photo"

    def photo_form_preview(self, obj):
        return _render_leadership_form_preview(obj)
    photo_form_preview.short_description = "Current Photo Preview"


@admin.register(AdditionalDirector)
class AdditionalDirectorAdmin(_ExecutiveLeadershipAdminBase):
    pass


@admin.register(HRHead)
class HRHeadAdmin(_ExecutiveLeadershipAdminBase):
    pass


class GalleryPhotoInline(admin.TabularInline):
    model = GalleryPhoto
    extra = 1
    fields = ('photo_preview', 'photo', 'image_url', 'tag', 'title', 'caption', 'show_in_home_celebrations', 'display_order', 'is_active')
    readonly_fields = ('photo_preview',)
    ordering = ('display_order', 'id')

    def photo_preview(self, obj):
        if obj.pk:
            return _render_admin_photo_preview(obj.photo_src, obj.title or obj.caption)
        return "-"
    photo_preview.short_description = "Preview"


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(admin.ModelAdmin):
    list_display = (
        'cover_preview', 'title', 'slug', 'album_type', 'photo_count',
        'target_collection_slug', 'display_order', 'is_active'
    )
    list_display_links = ('cover_preview', 'title')
    list_editable = ('display_order', 'is_active')
    list_filter = ('album_type', 'is_active')
    search_fields = ('title', 'slug', 'subtitle')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('display_order', 'id')
    inlines = [GalleryPhotoInline]

    def cover_preview(self, obj):
        return _render_admin_photo_preview(obj.cover_src, obj.title)
    cover_preview.short_description = "Cover"

    def photo_count(self, obj):
        return obj.photos.count()
    photo_count.short_description = "Photos"


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
    list_display = (
        'photo_preview', 'album', 'tag', 'title', 'caption',
        'show_in_home_celebrations', 'display_order', 'is_active'
    )
    list_display_links = ('photo_preview', 'title')
    list_editable = ('show_in_home_celebrations', 'display_order', 'is_active')
    list_filter = ('album', 'tag', 'show_in_home_celebrations', 'is_active')
    search_fields = ('tag', 'title', 'caption', 'album__title')
    ordering = ('album__display_order', 'display_order', 'id')

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title or obj.caption)
    photo_preview.short_description = "Photo"


@admin.register(HeroHighlightPhoto)
class HeroHighlightPhotoAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'title', 'display_order', 'is_active', 'created_at')
    list_display_links = ('photo_preview', 'title')
    list_editable = ('display_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'caption')
    ordering = ('display_order', 'id')
    fieldsets = (
        ('Photo Details', {
            'fields': ('title', 'caption'),
        }),
        ('Image Source (Upload photo OR paste URL)', {
            'fields': ('photo', 'image_url'),
        }),
        ('Display Settings', {
            'fields': ('display_order', 'is_active'),
        }),
    )

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title)
    photo_preview.short_description = "Preview"


@admin.register(CampusPhoto)
class CampusPhotoAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'title', 'location_section', 'badge_icon', 'display_order', 'is_active')
    list_display_links = ('photo_preview', 'title')
    list_editable = ('location_section', 'display_order', 'is_active')
    list_filter = ('location_section', 'is_active')
    search_fields = ('title', 'caption')
    ordering = ('display_order', 'id')

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title)
    photo_preview.short_description = "Photo"


@admin.register(JobFairPhoto)
class JobFairPhotoAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'title', 'top_badge', 'bottom_badge', 'display_order', 'is_active')
    list_display_links = ('photo_preview', 'title')
    list_editable = ('display_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'description', 'top_badge', 'bottom_badge')
    ordering = ('display_order', 'id')

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title)
    photo_preview.short_description = "Photo"


@admin.register(DevelopedProject)
class DevelopedProjectAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'title', 'category_badge', 'status_badge', 'show_on_home', 'display_order', 'is_active')
    list_display_links = ('photo_preview', 'title')
    list_editable = ('show_on_home', 'display_order', 'is_active')
    list_filter = ('category_badge', 'show_on_home', 'is_active')
    search_fields = ('title', 'home_card_title', 'short_summary', 'tech_stack')
    ordering = ('display_order', 'id')

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title)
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
        return mark_safe('<span style="color:#94A3B8; font-size:0.75rem;">Training Ongoing</span>')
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
        badge_styles = {
            'completed': ('#ECFDF5', '#059669', 'Completed'),
            'pending': ('#FEF2F2', '#DC2626', 'Pending'),
        }
        bg, color, label = badge_styles.get(obj.training_status, ('#EFF6FF', '#2563EB', 'Ongoing'))
        return format_html(
            '<span style="background:{}; color:{}; font-weight:700; padding:3px 8px; border-radius:6px; font-size:0.75rem;">{}</span>',
            bg, color, label
        )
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
    list_display = ('photo_preview', 'title', 'author', 'created_at')
    list_display_links = ('photo_preview', 'title')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo_src, obj.title)
    photo_preview.short_description = "Photo"


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'faculty_id', 'name', 'designation', 'department', 'phone', 'joining_date', 'monthly_salary', 'is_active')
    list_display_links = ('photo_preview', 'faculty_id', 'name')
    search_fields = ('faculty_id', 'name', 'phone', 'email', 'department')
    list_filter = ('department', 'is_active', 'joining_date')

    def photo_preview(self, obj):
        return _render_admin_photo_preview(obj.photo or '/static/images/director_vivek_kushawaha.webp', obj.name)
    photo_preview.short_description = "Photo"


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
        return mark_safe('<span style="color:#F59E0B; font-weight:600;">In Lab</span>')
    punch_out_display.short_description = "Punch Out"

    def hours_spent_display(self, obj):
        return format_html('<strong>{}</strong>', obj.hours_spent)
    hours_spent_display.short_description = "Duration"

    def status_badge(self, obj):
        badge_styles = {
            'present': ('#ECFDF5', '#059669', 'Present'),
            'late': ('#FFFBEB', '#D97706', 'Late'),
            'half_day': ('#EFF6FF', '#2563EB', 'Half Day'),
        }
        bg, color, label = badge_styles.get(obj.status, ('#FEF2F2', '#DC2626', 'Absent'))
        return format_html(
            '<span style="background:{}; color:{}; font-weight:800; padding:3px 8px; border-radius:6px; font-size:0.75rem;">{}</span>',
            bg, color, label
        )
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
    list_display = ('photo_preview', 'title', 'category', 'badge_text', 'is_breaking', 'is_pinned', 'is_active', 'published_date', 'views_count')
    list_display_links = ('photo_preview', 'title')
    list_filter = ('category', 'is_breaking', 'is_pinned', 'is_active', 'published_date')
    search_fields = ('title', 'short_description', 'full_content', 'author_or_source')
    list_editable = ('is_breaking', 'is_pinned', 'is_active')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_date'

    def photo_preview(self, obj):
        src = obj.image.url if obj.image else (obj.image_url or '/static/images/maurya_official_logo.webp')
        return _render_admin_photo_preview(src, obj.title)
    photo_preview.short_description = "Photo"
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


# -------------------------------------------------------------
# ONLINE EXAMINATION / TEST PORTAL ADMIN MANAGEMENT
# -------------------------------------------------------------
@admin.register(TestCategory)
class TestCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon_preview', 'active_tests_count', 'display_order', 'is_active', 'created_at')
    list_editable = ('display_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('display_order', 'name')

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _tests_count=Count('tests', filter=Q(tests__is_active=True))
        )

    def icon_preview(self, obj):
        return format_html(
            '<span style="display:inline-flex;align-items:center;gap:6px;">'
            '<i class="{}" style="color:#A81B1B;font-size:1rem;"></i>'
            '<code style="font-size:0.75rem;color:#64748B;">{}</code></span>',
            obj.icon_class or 'fas fa-laptop-code',
            obj.icon_class or 'fas fa-laptop-code',
        )
    icon_preview.short_description = "Icon"

    def active_tests_count(self, obj):
        return getattr(obj, '_tests_count', obj.tests.filter(is_active=True).count())
    active_tests_count.short_description = "Tests"


@admin.register(TestSubject)
class TestSubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon_preview', 'questions_count', 'display_order', 'is_active', 'created_at')
    list_editable = ('display_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description', 'topics')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('display_order', 'name')

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _q_count=Count('questions', filter=Q(questions__is_active=True))
        )

    def icon_preview(self, obj):
        return format_html(
            '<span style="display:inline-flex;align-items:center;gap:6px;">'
            '<i class="{}" style="color:{};font-size:1rem;"></i>'
            '<code style="font-size:0.75rem;color:#64748B;">{}</code></span>',
            obj.icon_class or 'fas fa-code',
            obj.badge_color or '#A81B1B',
            obj.icon_class or 'fas fa-code',
        )
    icon_preview.short_description = "Icon"

    def questions_count(self, obj):
        return getattr(obj, '_q_count', obj.questions.filter(is_active=True).count())
    questions_count.short_description = "Active Qs"


def _ensure_true_false_options(question):
    """Auto-populate True/False AnswerOptions when none exist for a true_false question."""
    if question and question.question_type == 'true_false' and not question.options.exists():
        expected = (question.expected_answer or 'true').strip().lower()
        AnswerOption.objects.create(
            question=question,
            option_text='True',
            is_correct=(expected in ('true', '1', 'yes', '')),
            order=1,
        )
        AnswerOption.objects.create(
            question=question,
            option_text='False',
            is_correct=(expected in ('false', '0', 'no')),
            order=2,
        )


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    fields = ('order', 'subject', 'question_type', 'question_text', 'marks', 'expected_answer', 'is_active')
    ordering = ('order', 'id')
    show_change_link = True


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category', 'exam_live_control', 'duration_display', 'questions_count_badge',
        'total_marks_badge', 'negative_marking_badge', 'show_on_home', 'is_published', 'is_active', 'display_order'
    )
    list_editable = ('show_on_home', 'is_published', 'is_active', 'display_order')
    list_filter = ('category', 'subjects', 'show_on_home', 'is_published', 'is_active', 'enable_negative_marking', 'allow_multiple_attempts')
    search_fields = ('title', 'short_description', 'eligibility', 'category__name', 'subjects__name')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('subjects',)
    ordering = ('display_order', '-created_at')
    readonly_fields = ('exam_live_control_detail',)
    actions = ['publish_tests_action', 'unpublish_tests_action', 'show_on_home_action', 'hide_from_home_action']
    inlines = [QuestionInline]
    fieldsets = (
        ('1. Test / Skill Assessment Information', {
            'fields': (
                ('title', 'slug'),
                ('category', 'eligibility'),
                'subjects',
                'short_description',
                'instructions',
            )
        }),
        ('2. Timing & Marking Rules', {
            'fields': (
                ('duration_minutes', 'passing_percentage'),
                ('enable_negative_marking', 'negative_marks_per_wrong'),
            )
        }),
        ('3. Homepage Visibility, Exam Behavior & Publishing', {
            'fields': (
                'exam_live_control_detail',
                ('allow_multiple_attempts', 'shuffle_questions', 'show_result_details'),
                ('show_on_home', 'is_published', 'is_active', 'display_order'),
            ),
            'description': 'Click "Active" to make the exam LIVE on the portal, or "Non-Active" to take it offline. You can also toggle "Show on home", "Is published", and "Is active" manually.'
        }),
    )

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:test_id>/set-active/',
                self.admin_site.admin_view(self.activate_test_view),
                name='test_set_active',
            ),
            path(
                '<int:test_id>/set-deactive/',
                self.admin_site.admin_view(self.deactivate_test_view),
                name='test_set_deactive',
            ),
        ]
        return custom_urls + urls

    def _set_test_live_status(self, request, test_id, make_live):
        test = get_object_or_404(Test.objects.select_related('category'), id=test_id)
        if not self.has_change_permission(request, test):
            raise PermissionDenied

        test.is_active = bool(make_live)
        test.is_published = bool(make_live)
        test.save(update_fields=['is_active', 'is_published', 'updated_at'])

        if make_live:
            if not test.category.is_active:
                self.message_user(
                    request,
                    f"'{test.title}' is marked Active, but its category '{test.category.name}' is inactive — activate the category to show it live.",
                    messages.WARNING,
                )
            elif test.questions.filter(is_active=True).count() == 0:
                self.message_user(
                    request,
                    f"'{test.title}' is now ACTIVE/LIVE, but it currently has 0 active questions. Add active questions so students can start it.",
                    messages.WARNING,
                )
            else:
                self.message_user(
                    request,
                    f"✅ '{test.title}' is now ACTIVE — Exam is LIVE!",
                    messages.SUCCESS,
                )
        else:
            self.message_user(
                request,
                f"⏸ '{test.title}' is now NON-ACTIVE — Exam is NOT live.",
                messages.INFO,
            )

        if request.GET.get('from') == 'change':
            return HttpResponseRedirect(reverse('admin:core_test_change', args=[test.id]))
        return HttpResponseRedirect(reverse('admin:core_test_changelist'))

    def activate_test_view(self, request, test_id):
        return self._set_test_live_status(request, test_id, make_live=True)

    def deactivate_test_view(self, request, test_id):
        return self._set_test_live_status(request, test_id, make_live=False)

    def _render_live_control_buttons(self, obj, from_change=False):
        if not obj or not obj.pk:
            return mark_safe('<span style="color:#64748B;font-size:0.82rem;">Save this test first to use Active / Non-Active buttons.</span>')

        suffix = '?from=change' if from_change else ''
        active_url = reverse('admin:test_set_active', args=[obj.id]) + suffix
        deactive_url = reverse('admin:test_set_deactive', args=[obj.id]) + suffix
        is_live = bool(obj.is_active and obj.is_published)

        if is_live:
            active_style = 'background:#059669;color:#ffffff;border:1px solid #059669;'
            deactive_style = 'background:#FEF2F2;color:#DC2626;border:1px solid #FCA5A5;'
            active_label = '✓ Active (Live)'
            deactive_label = 'Non-Active'
        else:
            active_style = 'background:#ECFDF5;color:#059669;border:1px solid #6EE7B7;'
            deactive_style = 'background:#DC2626;color:#ffffff;border:1px solid #DC2626;'
            active_label = 'Active'
            deactive_label = '⏸ Non-Active (Off)'

        btn_base = (
            'display:inline-flex;align-items:center;gap:4px;padding:4px 10px;'
            'border-radius:6px;font-size:0.75rem;font-weight:700;text-decoration:none;white-space:nowrap;'
        )
        return format_html(
            '<div style="display:inline-flex;align-items:center;gap:6px;flex-wrap:nowrap;">'
            '<a href="{}" style="{}{}" title="Click to make this exam LIVE">{}</a>'
            '<a href="{}" style="{}{}" title="Click to make this exam NOT live">{}</a>'
            '</div>',
            active_url, btn_base, active_style, active_label,
            deactive_url, btn_base, deactive_style, deactive_label,
        )

    def exam_live_control(self, obj):
        return self._render_live_control_buttons(obj, from_change=False)
    exam_live_control.short_description = "Exam Live (Active / Non-Active)"

    def exam_live_control_detail(self, obj):
        return self._render_live_control_buttons(obj, from_change=True)
    exam_live_control_detail.short_description = "Exam Live Control"

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category').annotate(
            _q_count=Count('questions', filter=Q(questions__is_active=True)),
            _total_marks=Sum('questions__marks', filter=Q(questions__is_active=True)),
        )

    def duration_display(self, obj):
        return f"{obj.duration_minutes} min"
    duration_display.short_description = "Duration"

    def questions_count_badge(self, obj):
        cnt = getattr(obj, '_q_count', 0) or 0
        color = '#059669' if cnt > 0 else '#DC2626'
        bg = '#ECFDF5' if cnt > 0 else '#FEF2F2'
        return format_html(
            '<span style="background:{};color:{};font-weight:700;padding:3px 9px;border-radius:6px;font-size:0.78rem;">{} Qs</span>',
            bg, color, cnt
        )
    questions_count_badge.short_description = "Questions"

    def total_marks_badge(self, obj):
        total = getattr(obj, '_total_marks', None)
        if total is None:
            total = 0
        return format_html('<strong>{}</strong>', total)
    total_marks_badge.short_description = "Total Marks"

    def negative_marking_badge(self, obj):
        if obj.enable_negative_marking:
            return format_html(
                '<span style="background:#FEF2F2;color:#DC2626;font-weight:700;padding:3px 8px;border-radius:6px;font-size:0.75rem;">-{} / wrong</span>',
                obj.negative_marks_per_wrong
            )
        return mark_safe('<span style="background:#F1F5F9;color:#475569;font-weight:600;padding:3px 8px;border-radius:6px;font-size:0.75rem;">Disabled</span>')
    negative_marking_badge.short_description = "Negative Marking"

    @admin.action(description="✅ Activate & Publish selected tests (Homepage + TEST page)")
    def publish_tests_action(self, request, queryset):
        updated = queryset.update(is_published=True, is_active=True, show_on_home=True)
        self.message_user(request, f"Activated and published {updated} test(s) on Homepage & TEST page.", messages.SUCCESS)

    @admin.action(description="⏸ Deactivate / Unpublish selected tests")
    def unpublish_tests_action(self, request, queryset):
        updated = queryset.update(is_published=False, is_active=False)
        self.message_user(request, f"Deactivated {updated} test(s). Existing results and certificates remain preserved.", messages.INFO)

    @admin.action(description="🏠 Show selected tests on Homepage")
    def show_on_home_action(self, request, queryset):
        updated = queryset.update(show_on_home=True)
        self.message_user(request, f"Enabled Homepage visibility for {updated} test(s).", messages.SUCCESS)

    @admin.action(description="🚫 Hide selected tests from Homepage")
    def hide_from_home_action(self, request, queryset):
        updated = queryset.update(show_on_home=False)
        self.message_user(request, f"Hid {updated} test(s) from Homepage.", messages.INFO)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for inst in instances:
            inst.save()
            if isinstance(inst, Question):
                _ensure_true_false_options(inst)
        formset.save_m2m()


class AnswerOptionInlineFormSet(BaseInlineFormSet):
    """Ensure MCQ/True-False questions with options designate at least one correct answer."""

    def clean(self):
        super().clean()
        if any(self.errors):
            return
        question = self.instance
        if not question or question.question_type not in ('mcq', 'true_false'):
            return

        active_forms = [
            form for form in self.forms
            if form.cleaned_data and not form.cleaned_data.get('DELETE', False)
            and (form.cleaned_data.get('option_text') or '').strip()
        ]
        if active_forms:
            if question.question_type == 'mcq' and len(active_forms) < 2:
                raise ValidationError("MCQ questions must have at least 2 answer options (4+ recommended).")
            if not any(form.cleaned_data.get('is_correct') for form in active_forms):
                raise ValidationError("Please mark at least one Answer Option as 'Is correct'.")


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    formset = AnswerOptionInlineFormSet
    extra = 4
    fields = ('order', 'option_text', 'is_correct')
    ordering = ('order', 'id')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        'short_question', 'test', 'subject', 'question_type',
        'marks', 'options_summary', 'is_active', 'order'
    )
    list_editable = ('marks', 'order', 'is_active')
    list_filter = ('subject', 'test__category', 'test', 'question_type', 'is_active')
    search_fields = ('question_text', 'explanation', 'expected_answer', 'test__title', 'subject__name')
    ordering = ('test', 'order', 'id')
    actions = ['activate_questions_action', 'deactivate_questions_action']
    inlines = [AnswerOptionInline]
    fieldsets = (
        ('1. Test, Subject & Classification', {
            'fields': (
                ('test', 'subject', 'question_type'),
                ('order', 'marks', 'negative_marks', 'is_active'),
            )
        }),
        ('2. Question Content', {
            'fields': (
                'question_text',
                'question_image',
                'code_snippet',
            )
        }),
        ('3. Answer & Explanation (Secured on Server)', {
            'fields': (
                'expected_answer',
                'case_sensitive',
                'explanation',
            ),
            'description': 'For MCQ / True-False questions, add Answer Options below and tick "Is correct". For Text / Coding questions, provide Expected Answer above.'
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('test', 'test__category', 'subject').prefetch_related('options')

    def short_question(self, obj):
        txt = (obj.question_text or '').strip().splitlines()[0]
        return txt[:80] + ('...' if len(txt) > 80 else '')
    short_question.short_description = "Question"

    def options_summary(self, obj):
        if obj.question_type in ('text', 'coding'):
            has_ans = bool((obj.expected_answer or '').strip() or any(o.is_correct for o in obj.options.all()))
            return mark_safe(
                '<span style="color:#059669;font-weight:700;">Expected Answer Set</span>'
                if has_ans else
                '<span style="color:#DC2626;font-weight:700;">Missing Expected Answer</span>'
            )
        opts = list(obj.options.all())
        correct_cnt = sum(1 for o in opts if o.is_correct)
        if not opts:
            return mark_safe('<span style="color:#DC2626;font-weight:700;">0 options</span>')
        color = '#059669' if correct_cnt >= 1 else '#DC2626'
        return format_html(
            '<span style="color:{};font-weight:700;">{} options ({} correct)</span>',
            color, len(opts), correct_cnt
        )
    options_summary.short_description = "Options / Answer"

    @admin.action(description="✅ Activate selected questions")
    def activate_questions_action(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"Activated {updated} question(s).", messages.SUCCESS)

    @admin.action(description="⏸ Deactivate selected questions")
    def deactivate_questions_action(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"Deactivated {updated} question(s).", messages.INFO)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        _ensure_true_false_options(form.instance)


@admin.register(AnswerOption)
class AnswerOptionAdmin(admin.ModelAdmin):
    list_display = ('option_text', 'question', 'is_correct', 'order')
    list_filter = ('is_correct', 'question__subject', 'question__test__category', 'question__test')
    search_fields = ('option_text', 'question__question_text')
    ordering = ('question', 'order', 'id')


class StudentTestResultInline(admin.TabularInline):
    model = TestResult
    extra = 0
    can_delete = False
    fields = ('test', 'obtained_marks', 'total_marks', 'percentage', 'passed', 'created_at')
    readonly_fields = fields


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 'father_name', 'college_name', 'university_name',
        'course_branch', 'year_semester', 'email', 'mobile_number', 'results_count', 'created_at'
    )
    list_filter = ('course_branch', 'year_semester', 'university_name', 'created_at')
    search_fields = (
        'full_name', 'father_name', 'college_name', 'university_name',
        'course_branch', 'email', 'mobile_number'
    )
    readonly_fields = ('session_key', 'ip_address', 'created_at', 'updated_at')
    inlines = [StudentTestResultInline]
    actions = ['export_students_csv']
    date_hierarchy = 'created_at'

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_res_count=Count('test_results'))

    def results_count(self, obj):
        return getattr(obj, '_res_count', obj.test_results.count())
    results_count.short_description = "Tests Taken"

    @admin.action(description="📥 Export selected students to Excel CSV")
    def export_students_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="skill_test_students.csv"'
        writer = csv.writer(response)
        writer.writerow([
            'Full Name', "Father's Name", 'College Name', 'University Name',
            'Course / Branch', 'Year / Semester', 'Email', 'Mobile Number', 'Registered At'
        ])
        for st in queryset:
            writer.writerow([
                st.full_name, st.father_name, st.college_name, st.university_name,
                st.course_branch, st.year_semester, st.email, st.mobile_number,
                st.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            ])
        return response


class StudentAnswerInline(admin.TabularInline):
    model = StudentAnswer
    extra = 0
    can_delete = False
    fields = ('question', 'selected_option', 'text_answer', 'is_attempted', 'is_correct', 'marks_awarded', 'answered_at')
    readonly_fields = fields


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'student_email', 'test', 'status', 'started_at', 'expires_at', 'submitted_at')
    list_filter = ('status', 'test__category', 'test', 'started_at')
    search_fields = ('student_name', 'student_email', 'test__title', 'attempt_token')
    readonly_fields = (
        'attempt_token', 'test', 'student_profile', 'student', 'user', 'student_name',
        'student_email', 'question_order', 'started_at', 'expires_at',
        'submitted_at', 'ip_address'
    )
    inlines = [StudentAnswerInline]
    date_hierarchy = 'started_at'


@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'selected_option', 'is_attempted', 'is_correct', 'marks_awarded', 'answered_at')
    list_filter = ('is_correct', 'is_attempted', 'attempt__test__category', 'attempt__test')
    search_fields = ('attempt__student_name', 'question__question_text', 'text_answer')
    readonly_fields = ('attempt', 'question', 'selected_option', 'text_answer', 'is_attempted', 'is_correct', 'marks_awarded', 'answered_at')


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = (
        'student_name', 'student_email', 'college_display', 'test', 'score_display',
        'percentage_badge', 'pass_fail_badge', 'certificate_badge', 'correct_wrong_summary', 'created_at'
    )
    list_filter = ('passed', 'test__category', 'test', 'created_at')
    search_fields = (
        'student_name', 'student_email', 'test__title',
        'student_profile__college_name', 'student_profile__mobile_number',
        'skill_certificate__certificate_id'
    )
    readonly_fields = (
        'attempt', 'test', 'student_profile', 'student', 'user', 'student_name', 'student_email',
        'total_questions', 'correct_answers', 'wrong_answers', 'unattempted_questions',
        'total_marks', 'obtained_marks', 'negative_marks_deducted',
        'percentage', 'passed', 'time_taken_seconds', 'created_at'
    )
    actions = ['export_results_csv']
    date_hierarchy = 'created_at'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'test', 'test__category', 'attempt', 'student', 'student_profile', 'skill_certificate'
        )

    def college_display(self, obj):
        if obj.student_profile and obj.student_profile.college_name:
            return obj.student_profile.college_name
        if obj.student and obj.student.college:
            return obj.student.college
        return '—'
    college_display.short_description = "College"

    def score_display(self, obj):
        return f"{obj.obtained_marks} / {obj.total_marks}"
    score_display.short_description = "Marks"

    def percentage_badge(self, obj):
        return format_html('<strong>{}%</strong>', obj.percentage)
    percentage_badge.short_description = "Percentage"

    def pass_fail_badge(self, obj):
        if obj.passed:
            return mark_safe('<span style="background:#ECFDF5;color:#059669;font-weight:800;padding:3px 10px;border-radius:6px;font-size:0.75rem;">PASS</span>')
        return mark_safe('<span style="background:#FEF2F2;color:#DC2626;font-weight:800;padding:3px 10px;border-radius:6px;font-size:0.75rem;">FAIL</span>')
    pass_fail_badge.short_description = "Status"

    def certificate_badge(self, obj):
        cert = getattr(obj, 'skill_certificate', None)
        if cert:
            return format_html('<code style="color:#A81B1B;font-weight:700;">{}</code>', cert.certificate_id)
        return '—'
    certificate_badge.short_description = "Certificate ID"

    def correct_wrong_summary(self, obj):
        return format_html(
            '<span style="color:#059669;font-weight:700;">✓ {}</span> | '
            '<span style="color:#DC2626;font-weight:700;">✗ {}</span> | '
            '<span style="color:#64748B;">– {}</span>',
            obj.correct_answers, obj.wrong_answers, obj.unattempted_questions
        )
    correct_wrong_summary.short_description = "C / W / Skip"

    @admin.action(description="📥 Export selected results to Excel CSV")
    def export_results_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="skill_test_results.csv"'
        writer = csv.writer(response)
        writer.writerow([
            'Student Name', "Father's Name", 'College Name', 'University Name',
            'Course / Branch', 'Year / Semester', 'Email', 'Mobile Number',
            'Test Name', 'Total Questions', 'Correct', 'Wrong', 'Unattempted',
            'Total Marks', 'Obtained Marks', 'Negative Marks Deducted',
            'Percentage', 'Status', 'Certificate ID', 'Submitted Date'
        ])
        for res in queryset.select_related('test', 'student_profile', 'student', 'skill_certificate'):
            prof = res.student_profile
            reg = res.student
            cert = getattr(res, 'skill_certificate', None)
            writer.writerow([
                res.student_name,
                prof.father_name if prof else (reg.father_name if reg else ''),
                prof.college_name if prof else (reg.college if reg else ''),
                prof.university_name if prof else '',
                prof.course_branch if prof else (reg.branch if reg else ''),
                prof.year_semester if prof else (reg.year_of_study if reg else ''),
                res.student_email,
                prof.mobile_number if prof else (reg.phone if reg else ''),
                res.test.title,
                res.total_questions,
                res.correct_answers,
                res.wrong_answers,
                res.unattempted_questions,
                res.total_marks,
                res.obtained_marks,
                res.negative_marks_deducted,
                f"{res.percentage}%",
                res.status_label,
                cert.certificate_id if cert else '',
                res.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            ])
        return response


@admin.register(SkillTestCertificate)
class SkillTestCertificateAdmin(admin.ModelAdmin):
    list_display = (
        'certificate_id', 'student_name', 'father_name', 'college_name',
        'test_name', 'obtained_percentage', 'result_status', 'issue_date', 'is_valid', 'pdf_link'
    )
    list_editable = ('is_valid',)
    list_filter = ('is_valid', 'result_status', 'test', 'issue_date')
    search_fields = ('certificate_id', 'student_name', 'father_name', 'college_name', 'test_name')
    readonly_fields = (
        'result', 'student_profile', 'test', 'certificate_id',
        'obtained_marks', 'total_marks', 'obtained_percentage', 'result_status', 'created_at'
    )
    actions = ['export_certificates_csv']
    date_hierarchy = 'issue_date'

    def pdf_link(self, obj):
        if obj.is_valid and obj.certificate_id:
            url = reverse('skill_certificate_pdf', args=[obj.certificate_id])
            return format_html('<a href="{}" target="_blank" style="color:#A81B1B;font-weight:700;">View PDF</a>', url)
        return '—'
    pdf_link.short_description = "PDF"

    @admin.action(description="📥 Export selected certificates to Excel CSV")
    def export_certificates_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="skill_test_certificates.csv"'
        writer = csv.writer(response)
        writer.writerow([
            'Certificate ID', 'Student Name', "Father's Name", 'College Name',
            'University Name', 'Course / Branch', 'Test Name',
            'Obtained Marks', 'Total Marks', 'Percentage', 'Result Status',
            'Issue Date', 'Valid'
        ])
        for c in queryset:
            writer.writerow([
                c.certificate_id, c.student_name, c.father_name, c.college_name,
                c.university_name, c.course_branch, c.test_name,
                c.obtained_marks, c.total_marks, f"{c.obtained_percentage}%",
                c.result_status, c.issue_date.strftime('%Y-%m-%d'),
                'Yes' if c.is_valid else 'No',
            ])
        return response




