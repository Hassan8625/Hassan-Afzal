from django import forms
from .models import Bio
from education.models import Education
from experience.models import Experience
from skills.models import Skill
from projects.models import Project

class BioForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False)
    class Meta:
        model = Bio
        fields = ['name', 'job_title', 'profile_picture', 'description', 'about_me', 'email', 'phone', 'city', 'github_url', 'linkedin_url', 'university', 'degree_program', 'status']

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['degree', 'institution', 'start_date', 'end_date', 'description', 'order']

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ['job_title', 'company', 'location', 'start_date', 'end_date', 'description', 'is_current', 'order']

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'category', 'proficiency', 'icon']

class ProjectForm(forms.ModelForm):
    image = forms.ImageField(required=False)
    class Meta:
        model = Project
        fields = ['title', 'description', 'technologies', 'image', 'live_url', 'github_url', 'order']
