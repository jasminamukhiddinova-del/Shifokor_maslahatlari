from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Profile, Advice, Article, Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']   # modeldagi maydon nomi
        labels = {
            'text': 'Izoh yozing'   # ekranda ko‘rinadigan yozuv
        }

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title', 'file']   # modeldagi maydonlar
        labels = {
            'title': 'Sarlavha',
            'file': 'Fayl'
        }

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Foydalanuvchi nomi",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

class UzbekUserCreationForm(UserCreationForm):
    ROLE_CHOICES = (
        ('doctor', 'Shifokor'),
        ('patient', 'Bemor'),
    )
    username = forms.CharField(label="Foydalanuvchi nomi")
    password1 = forms.CharField(label="Parol", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Parolni tasdiqlang", widget=forms.PasswordInput)
    role = forms.ChoiceField(label="Rolni tanlang", choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ("username", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            Profile.objects.get_or_create(user=user, defaults={'role': self.cleaned_data['role']})
        return user
    
class AdviceForm(forms.ModelForm):
    class Meta:
        model = Advice
        fields = ['title', 'izoh']




class EditProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=50, required=False, label="Ism",
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ismingiz'})
    )
    last_name = forms.CharField(
        max_length=50, required=False, label="Familiya",
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Familiyangiz'})
    )
    email = forms.EmailField(
        required=False, label="Email",
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Email'})
    )
    phone = forms.CharField(
        max_length=20, required=False, label="Telefon",
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+998 90 123 45 67'})
    )
    bio = forms.CharField(
        required=False, label="Haqida",
        widget=forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'O\'zingiz haqingizda...'})
    )
    avatar = forms.ImageField(
        required=False, label="Rasm",
        widget=forms.FileInput(attrs={'class': 'form-input'})
    )

    class Meta:
        model = Profile
        fields = ['phone', 'bio', 'avatar']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['email'].initial = self.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            self.user.first_name = self.cleaned_data.get('first_name', '')
            self.user.last_name = self.cleaned_data.get('last_name', '')
            self.user.email = self.cleaned_data.get('email', '')
            self.user.save()
        if commit:
            profile.save()
        return profile
