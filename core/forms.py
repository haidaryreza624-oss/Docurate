from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import PDFDocument, Rating
from django.core.exceptions import ValidationError
import os


def validate_pdf_file(file):
    valid_ext = ['.pdf']
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in valid_ext:
        raise ValidationError('Only PDF files are allowed.')
    max_size = 10 * 1024 * 1024  # 10MB
    if file.size > max_size:
        raise ValidationError('PDF file too large (max 10MB).')


def validate_image_file(file):
    valid_ext = ['.jpg', '.jpeg', '.png']
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in valid_ext:
        raise ValidationError('Only .jpg, .jpeg, .png images are allowed.')
    max_size = 5 * 1024 * 1024  # 5MB
    if file.size > max_size:
        raise ValidationError('Image file too large (max 5MB).')


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply bootstrap classes
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username'})
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'you@example.com'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})


class DocumentForm(forms.ModelForm):
    class Meta:
        model = PDFDocument
        fields = ['title', 'description', 'cover_image', 'pdf_file']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].widget = forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Title', 'maxlength': 255})
        self.fields['description'].widget = forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Short description'})
        self.fields['cover_image'].widget = forms.ClearableFileInput(attrs={'class': 'form-control'})
        self.fields['pdf_file'].widget = forms.ClearableFileInput(attrs={'class': 'form-control'})

    def clean_cover_image(self):
        img = self.cleaned_data.get('cover_image')
        if img:
            validate_image_file(img)
        return img

    def clean_pdf_file(self):
        pdf = self.cleaned_data.get('pdf_file')
        if pdf:
            validate_pdf_file(pdf)
        return pdf


class RatingForm(forms.ModelForm):
    stars = forms.IntegerField(min_value=1, max_value=5, widget=forms.NumberInput(attrs={'class': 'form-control', 'type': 'number', 'min':1, 'max':5}))

    class Meta:
        model = Rating
        fields = ['stars']
