from django import forms
from django.utils import timezone

from .models import PickupRequest


class PickupRequestForm(forms.ModelForm):
    class Meta:
        model = PickupRequest
        fields = ['address', 'waste_type', 'preferred_date', 'notes']
        widgets = {
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'waste_type': forms.Select(attrs={'class': 'form-select'}),
            'preferred_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if self.is_bound and self.errors.get(name):
                existing = field.widget.attrs.get('class', '')
                field.widget.attrs['class'] = f'{existing} is-invalid'.strip()

    def clean_preferred_date(self):
        chosen = self.cleaned_data['preferred_date']
        if chosen < timezone.localdate():
            raise forms.ValidationError("Please choose today or a future date.")
        return chosen