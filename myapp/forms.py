"""
Forms — Django Forms / ModelForms with validation.
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile, Booking, Review, ContactUs


# ═══════════════════════════════════════════════
# AUTH FORMS
# ═══════════════════════════════════════════════

class RegistrationForm(UserCreationForm):
    """Extended registration form with email and name fields."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email address'
        })
    )
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First name'
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last name'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Username'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email


class LoginForm(forms.Form):
    """Simple login form."""
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password'
    }))


# ═══════════════════════════════════════════════
# PROFILE FORM
# ═══════════════════════════════════════════════

class UserProfileForm(forms.ModelForm):
    """Edit user profile details."""
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = UserProfile
        fields = ['phone', 'address', 'date_of_birth', 'profile_pic']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Address'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'profile_pic': forms.FileInput(attrs={'class': 'form-control'}),
        }


# ═══════════════════════════════════════════════
# BOOKING FORM
# ═══════════════════════════════════════════════

class BookingForm(forms.Form):
    """Booking slot selection form."""
    booking_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    slot_time = forms.TimeField(
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    seats_count = forms.IntegerField(
        min_value=1,
        max_value=10,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1',
            'max': '10'
        })
    )


# ═══════════════════════════════════════════════
# PAYMENT FORM (mock)
# ═══════════════════════════════════════════════

class PaymentForm(forms.Form):
    """Mock payment form with card/UPI fields."""
    PAYMENT_CHOICES = [
        ('card', 'Credit/Debit Card'),
        ('upi', 'UPI'),
        ('wallet', 'Wallet'),
    ]
    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    # Card fields
    card_number = forms.CharField(
        max_length=19, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '1234 5678 9012 3456',
            'maxlength': '19'
        })
    )
    card_expiry = forms.CharField(
        max_length=5, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'MM/YY'
        })
    )
    card_cvv = forms.CharField(
        max_length=4, required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'CVV',
            'maxlength': '4'
        })
    )
    card_name = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Name on card'
        })
    )
    # UPI field
    upi_id = forms.CharField(
        max_length=50, required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'yourname@upi'
        })
    )

    def clean(self):
        cleaned = super().clean()
        method = cleaned.get('payment_method')
        if method == 'card':
            if not cleaned.get('card_number'):
                self.add_error('card_number', 'Card number is required.')
            if not cleaned.get('card_expiry'):
                self.add_error('card_expiry', 'Expiry date is required.')
            if not cleaned.get('card_cvv'):
                self.add_error('card_cvv', 'CVV is required.')
        elif method == 'upi':
            if not cleaned.get('upi_id'):
                self.add_error('upi_id', 'UPI ID is required.')
        return cleaned


# ═══════════════════════════════════════════════
# REVIEW FORM
# ═══════════════════════════════════════════════

class ReviewForm(forms.ModelForm):
    """Star rating + comment review form."""
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.HiddenInput(attrs={'id': 'rating-input'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience...'
            }),
        }


# ═══════════════════════════════════════════════
# CONTACT FORM
# ═══════════════════════════════════════════════

class ContactForm(forms.ModelForm):
    """Contact Us form."""
    class Meta:
        model = ContactUs
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Your message...'}),
        }
