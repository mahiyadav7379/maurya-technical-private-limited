from datetime import date, timedelta
from django.contrib import admin, messages
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.core.files.base import ContentFile
from django.http import HttpResponseRedirect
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
        'Branch',             # 25. City Branches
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



