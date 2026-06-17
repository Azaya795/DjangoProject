from django import forms
from django.contrib.auth.password_validation import validate_password
from .models import User,Post,Comment,Group

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        label='Нууц үг',
        widget=forms.PasswordInput(),
        validators=[validate_password]
    )
    password2 = forms.CharField(
        label='Нууц үг давтах',
        widget=forms.PasswordInput()
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'bio', 'avatar']
        labels = {
            'username': 'Хэрэглэгчийн нэр',
            'first_name': 'Нэр',
            'last_name': 'Овог',
            'email': 'Имэйл',
            'bio': 'Танилцуулга',
            'avatar': 'Профайл зураг',
        }
        widgets = {
            'username': forms.TextInput(),
            'email': forms.EmailInput(),
            'bio': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_password2(self):
        pw1 = self.cleaned_data.get('password')
        pw2 = self.cleaned_data.get('password2')
        if pw1 and pw2 and pw1 != pw2:
            raise forms.ValidationError('Нууц үг таарахгүй байна.')
        return pw2

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Энэ имэйл аль хэдийн бүртгэлтэй байна.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user
    
class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ['name', 'description', 'is_private']
        labels = {
            'name': 'Группын нэр',
            'description': 'Тайлбар',
            'is_private': 'Хаалттай групп',
        }

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content', 'image']
        labels = {
            'content': 'Агуулга',
            'image': 'Зураг (заавал биш)',
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Юу бодож байна вэ ?'}),
            'location': forms.TextInput(attrs={'placeholder': 'Байршилаа оруулна уу...'}),
        }
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        labels = {
            'content': 'Сэтгэгдэл',
        }
        widgets = {
            'content': forms.Textarea(attrs={'placeholder': 'Сэтгэгдэл бичих...'}),
        }

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'bio', 'avatar']
        labels = {
            'first_name': 'Нэр',
            'last_name': 'Овог',
            'email': 'Имэйл',
            'bio': 'Танилцуулга',
            'avatar': 'Профайл зураг',
        }
        widgets = {
            'email': forms.EmailInput(),
            'bio': forms.Textarea(),
        }