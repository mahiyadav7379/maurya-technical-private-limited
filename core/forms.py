import re
from django import forms
from .models import Registration, ContactMessage
from .utils import validate_indian_phone, validate_strict_email, validate_uploaded_image


class RegistrationForm(forms.ModelForm):
    photo = forms.FileField(
        required=False,
        label="Upload Photo",
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.jpg,.jpeg,.png,image/jpeg,image/png',
            'id': 'id_photo',
        })
    )
    password = forms.CharField(
        required=True,
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min 8 chars (letter + number)',
            'id': 'id_password',
            'autocomplete': 'new-password',
        })
    )
    confirm_password = forms.CharField(
        required=True,
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm account password',
            'id': 'id_confirm_password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = Registration
        fields = ['full_name', 'phone', 'email', 'photo', 'password']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name (letters only)',
                'id': 'id_full_name',
                'autocomplete': 'name',
                'maxlength': '150',
                'required': 'required',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '10-digit mobile number',
                'id': 'id_phone',
                'maxlength': '10',
                'inputmode': 'numeric',
                'pattern': '[6-9][0-9]{9}',
                'autocomplete': 'tel',
                'required': 'required',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter active email address',
                'id': 'id_email',
                'autocomplete': 'email',
                'required': 'required',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.validated_photo_file = None
        self.validated_photo_name = ''

    def clean_full_name(self):
        name = (self.cleaned_data.get('full_name') or '').strip()
        if len(name) < 2:
            raise forms.ValidationError("Full name must be at least 2 characters long.")
        if len(name) > 150:
            raise forms.ValidationError("Full name cannot exceed 150 characters.")
        if not re.match(r"^[a-zA-Z\s.'\-\u0900-\u097F]+$", name) or len(re.findall(r'[a-zA-Z\u0900-\u097F]', name)) < 2:
            raise forms.ValidationError("Please enter a valid full name using letters only.")
        return name

    def clean_email(self):
        email = self.cleaned_data.get('email')
        is_valid, result = validate_strict_email(email)
        if not is_valid:
            raise forms.ValidationError(result)
        if Registration.objects.filter(email__iexact=result).exists():
            raise forms.ValidationError(
                "This email address is already registered. Please log in to your Student Portal."
            )
        return result

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        is_valid, result = validate_indian_phone(phone)
        if not is_valid:
            raise forms.ValidationError(result)
        if Registration.objects.filter(phone=result).exists():
            raise forms.ValidationError(
                "This mobile number is already registered. Please use your own number or log in."
            )
        return result

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if not photo:
            return None
        is_valid, result, safe_name = validate_uploaded_image(photo)
        if not is_valid:
            raise forms.ValidationError(result)
        self.validated_photo_file = result
        self.validated_photo_name = safe_name
        return result

    def clean_password(self):
        password = self.cleaned_data.get('password') or ''
        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")
        if not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
            raise forms.ValidationError("Password must include at least one letter and one number.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Password and Confirm Password do not match.")
        return cleaned_data


class StudentProfileForm(forms.ModelForm):
    """Validates safe editable fields for a logged-in student's profile."""

    photo = forms.FileField(required=False)

    class Meta:
        model = Registration
        fields = ['full_name', 'phone', 'whatsapp_number', 'college', 'branch', 'dob', 'city', 'photo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.validated_photo_file = None

    def clean_full_name(self):
        name = (self.cleaned_data.get('full_name') or '').strip()
        if len(name) < 2 or len(name) > 150:
            raise forms.ValidationError("Full name must be between 2 and 150 characters.")
        if not re.match(r"^[a-zA-Z\s.'\-\u0900-\u097F]+$", name) or len(re.findall(r'[a-zA-Z\u0900-\u097F]', name)) < 2:
            raise forms.ValidationError("Please enter a valid full name.")
        return name

    def clean_phone(self):
        phone = (self.cleaned_data.get('phone') or '').strip()
        is_valid, result = validate_indian_phone(phone)
        if not is_valid:
            raise forms.ValidationError(result)
        qs = Registration.objects.filter(phone=result)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("This mobile number is already linked to another student account.")
        return result

    def clean_whatsapp_number(self):
        wa = (self.cleaned_data.get('whatsapp_number') or '').strip()
        if not wa:
            return ''
        is_valid, result = validate_indian_phone(wa)
        if not is_valid:
            raise forms.ValidationError(f"WhatsApp number: {result}")
        return result

    def clean_photo(self):
        photo = self.files.get('photo')
        if not photo:
            return self.instance.photo if self.instance else None
        is_valid, result, _safe_name = validate_uploaded_image(photo)
        if not is_valid:
            raise forms.ValidationError(result)
        self.validated_photo_file = result
        return result

    def clean_college(self):
        return (self.cleaned_data.get('college') or '').strip()[:200]

    def clean_branch(self):
        return (self.cleaned_data.get('branch') or '').strip()[:100]

    def clean_dob(self):
        return (self.cleaned_data.get('dob') or '').strip()[:50]

    def clean_city(self):
        return (self.cleaned_data.get('city') or '').strip()[:100] or 'Lucknow'


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email'}),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Mobile Number',
                'maxlength': '13',
                'oninput': "this.value = this.value.replace(/[^0-9+ ]/g, '');",
            }),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Your Message'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        is_valid, result = validate_indian_phone(phone)
        if not is_valid:
            raise forms.ValidationError(result)
        return result


class CertificateSearchForm(forms.Form):
    certificate_number = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter Certificate ID (e.g. MT-2026-1001)'
        })
    )
