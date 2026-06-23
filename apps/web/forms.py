from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from apps.candidates.models import CandidateProfile, Resume
from apps.interviews.models import Interview
from apps.jobs.models import Job, Skill
from apps.recruiters.models import Company, RecruiterProfile

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(
        choices=[('candidate', 'Candidate'), ('recruiter', 'Recruiter')],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']
        user.is_verified = True
        if commit:
            user.save()
            if user.role == 'candidate':
                CandidateProfile.objects.create(
                    user=user,
                    full_name=user.username,
                    email=user.email,
                )
            else:
                RecruiterProfile.objects.create(user=user)
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


class CandidateProfileForm(forms.ModelForm):
    class Meta:
        model = CandidateProfile
        fields = [
            'full_name', 'email', 'phone', 'degree', 'college', 'experience',
            'github_link', 'linkedin_link', 'portfolio_link',
        ]
        widgets = {f: forms.TextInput(attrs={'class': 'form-control'}) for f in [
            'full_name', 'email', 'phone', 'degree', 'college',
            'github_link', 'linkedin_link', 'portfolio_link',
        ]}
        widgets['experience'] = forms.NumberInput(attrs={'class': 'form-control'})


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['file']
        widgets = {'file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.docx'})}


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'website', 'description']
        widgets = {f: forms.TextInput(attrs={'class': 'form-control'}) for f in ['name', 'website']}
        widgets['description'] = forms.Textarea(attrs={'class': 'form-control', 'rows': 4})


class JobForm(forms.ModelForm):
    required_skills = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = Job
        fields = ['title', 'company', 'description', 'required_skills', 'experience_required', 'location', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'company': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'experience_required': forms.NumberInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ['date_time', 'location_or_link', 'notes']
        widgets = {
            'date_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'location_or_link': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ChatbotForm(forms.Form):
    message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Ask about resumes, interviews, skills...'}),
    )
