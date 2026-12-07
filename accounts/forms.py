import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Profile

User = get_user_model()

# Optional leading +, then 7-15 digits (accepts local and international numbers).
PHONE_NUMBER_PATTERN = re.compile(r'^\+?[0-9]{7,15}$')


class SignupForm(UserCreationForm):
    """Resident signup: username, email and phone number are all required.

    Staff and admin accounts are created with ``createsuperuser`` or through the
    Django admin, which never touch this form, so they are unaffected.
    """

    email = forms.EmailField(
        required=True,
        help_text='Used for pickup confirmations.',
        widget=forms.EmailInput(attrs={'autocomplete': 'email'}),
    )
    phone_number = forms.CharField(
        required=True,
        max_length=20,
        help_text='Contact number the collection crew can call, e.g. 0971234567.',
        widget=forms.TextInput(attrs={'autocomplete': 'tel'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'phone_number')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            if self.is_bound and self.errors.get(name):
                field.widget.attrs['class'] += ' is-invalid'

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number'].strip().replace(' ', '')
        if not PHONE_NUMBER_PATTERN.match(phone_number):
            raise forms.ValidationError(
                'Enter a valid phone number: 7-15 digits, optional leading +.'
            )
        if Profile.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError(
                'An account with this phone number already exists.'
            )
        return phone_number

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.phone_number = self.cleaned_data['phone_number']
            profile.save()
        return user
