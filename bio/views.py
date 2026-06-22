import json
from functools import wraps
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.middleware.csrf import get_token
from .models import Bio, ContactMessage
from education.models import Education
from skills.models import Skill
from experience.models import Experience
from projects.models import Project
from .forms import BioForm, EducationForm, ExperienceForm, SkillForm, ProjectForm


def admin_required(view_func):
    """
    Gates the real-time editor's mutating API endpoints behind an actual
    Django session. The 'Edit Mode' password box in the UI is a convenience
    prompt only — this decorator is what actually enforces it server-side.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.is_staff):
            return JsonResponse({'status': 'error', 'message': 'Authentication required.'}, status=403)
        return view_func(request, *args, **kwargs)
    return wrapper


@require_http_methods(['POST'])
def login_api(request):
    """
    Authenticates against the site's designated admin account (the first
    superuser) using the password submitted from the Edit Mode modal.
    """
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)

    password = data.get('password', '')
    admin_user = User.objects.filter(is_superuser=True).order_by('id').first()
    if not admin_user:
        return JsonResponse({
            'status': 'error',
            'message': 'No admin account configured. Run "manage.py createsuperuser".'
        }, status=500)

    user = authenticate(request, username=admin_user.username, password=password)
    if user is not None:
        auth_login(request, user)
        # auth_login() rotates the CSRF token (token-fixation prevention), so the
        # frontend must pick up the new one or every subsequent request 403s.
        return JsonResponse({'status': 'success', 'csrf_token': get_token(request)})

    return JsonResponse({'status': 'error', 'message': 'Incorrect password! Access denied.'}, status=403)


@require_http_methods(['POST'])
def logout_api(request):
    auth_logout(request)
    return JsonResponse({'status': 'success'})


def portfolio_index(request):
    bio = Bio.objects.first()
    education_list = Education.objects.all().order_by('order')
    
    # Fetch and group skills by category
    skills = Skill.objects.all().order_by('category', '-proficiency')
    skills_by_category = {}
    for skill in skills:
        cat = skill.get_category_display()
        if cat not in skills_by_category:
            skills_by_category[cat] = []
        skills_by_category[cat].append(skill)
        
    experience_list = Experience.objects.all().order_by('order')
    projects_list = Project.objects.all().order_by('order')

    message_success = None
    if request.method == 'POST':
        # Dynamic handling for contact form submissions when running locally
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Save to database
        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        
        # Message is successfully submitted
        message_success = f"Thank you, {name}! Your message has been received."

    context = {
        'bio': bio,
        'education_list': education_list,
        'skills_by_category': skills_by_category,
        'experience_list': experience_list,
        'projects_list': projects_list,
        'message_success': message_success,
        'is_admin': request.user.is_authenticated and request.user.is_staff,
    }

    return render(request, 'index.html', context)


# ==============================================================================
# REAL-TIME CRUD API ENDPOINTS (Model-View-Template Interaction)
# ==============================================================================

@admin_required
@require_http_methods(['POST'])
def update_bio_api(request):
    """
    Updates the single Bio instance. Supports both full Form and partial JSON.
    """
    bio = Bio.objects.first()
    if not bio:
        bio = Bio.objects.create(
            name="New User", job_title="Developer", description="Add bio description..."
        )

    # Check if content type is JSON (for inline single field saves)
    if request.content_type == 'application/json':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
        
        # We perform partial validation: create a form with existing instance and merge data
        merged_data = {
            'name': data.get('name', bio.name),
            'job_title': data.get('job_title', bio.job_title),
            'description': data.get('description', bio.description),
            'about_me': data.get('about_me', bio.about_me),
            'email': data.get('email', bio.email),
            'phone': data.get('phone', bio.phone),
            'city': data.get('city', bio.city),
            'github_url': data.get('github_url', bio.github_url),
            'linkedin_url': data.get('linkedin_url', bio.linkedin_url),
            'university': data.get('university', bio.university),
            'degree_program': data.get('degree_program', bio.degree_program),
            'status': data.get('status', bio.status),
        }
        form = BioForm(merged_data, instance=bio)
    else:
        # standard POST / files (profile picture update)
        form = BioForm(request.POST, request.FILES, instance=bio)

    if form.is_valid():
        saved_bio = form.save()
        return JsonResponse({
            'status': 'success',
            'data': {
                'name': saved_bio.name,
                'job_title': saved_bio.job_title,
                'description': saved_bio.description,
                'about_me': saved_bio.about_me,
                'email': saved_bio.email,
                'phone': saved_bio.phone,
                'city': saved_bio.city,
                'github_url': saved_bio.github_url or '',
                'linkedin_url': saved_bio.linkedin_url or '',
                'profile_picture': saved_bio.profile_picture.url if saved_bio.profile_picture else '',
                'university': saved_bio.university,
                'degree_program': saved_bio.degree_program,
                'status': saved_bio.status
            }
        })
    else:
        return JsonResponse({'status': 'error', 'errors': form.errors.get_json_data()}, status=400)


@admin_required
@require_http_methods(['POST', 'DELETE'])
def education_api(request, id=None):
    """
    Handles Create, Update, and Delete operations for Education.
    """
    if request.method == 'DELETE':
        if not id:
            return JsonResponse({'status': 'error', 'message': 'ID required for deletion'}, status=400)
        edu = get_object_or_404(Education, id=id)
        edu.delete()
        return JsonResponse({'status': 'success', 'message': 'Education entry deleted'})

    # Otherwise it's a POST (Create or Update)
    if id:
        edu = get_object_or_404(Education, id=id)
        form = EducationForm(request.POST, instance=edu)
    else:
        form = EducationForm(request.POST)

    if form.is_valid():
        saved_edu = form.save()
        return JsonResponse({
            'status': 'success',
            'data': {
                'id': saved_edu.id,
                'degree': saved_edu.degree,
                'institution': saved_edu.institution,
                'start_date': saved_edu.start_date,
                'end_date': saved_edu.end_date,
                'description': saved_edu.description or '',
                'order': saved_edu.order
            }
        })
    return JsonResponse({'status': 'error', 'errors': form.errors.get_json_data()}, status=400)


@admin_required
@require_http_methods(['POST', 'DELETE'])
def experience_api(request, id=None):
    """
    Handles Create, Update, and Delete operations for Experience.
    """
    if request.method == 'DELETE':
        if not id:
            return JsonResponse({'status': 'error', 'message': 'ID required for deletion'}, status=400)
        exp = get_object_or_404(Experience, id=id)
        exp.delete()
        return JsonResponse({'status': 'success', 'message': 'Experience entry deleted'})

    if id:
        exp = get_object_or_404(Experience, id=id)
        form = ExperienceForm(request.POST, instance=exp)
    else:
        form = ExperienceForm(request.POST)

    if form.is_valid():
        saved_exp = form.save()
        return JsonResponse({
            'status': 'success',
            'data': {
                'id': saved_exp.id,
                'job_title': saved_exp.job_title,
                'company': saved_exp.company,
                'location': saved_exp.location or '',
                'start_date': saved_exp.start_date,
                'end_date': saved_exp.end_date,
                'description': saved_exp.description or '',
                'is_current': saved_exp.is_current,
                'order': saved_exp.order
            }
        })
    return JsonResponse({'status': 'error', 'errors': form.errors.get_json_data()}, status=400)


@admin_required
@require_http_methods(['POST', 'DELETE'])
def skills_api(request, id=None):
    """
    Handles Create, Update, and Delete operations for Skills.
    """
    if request.method == 'DELETE':
        if not id:
            return JsonResponse({'status': 'error', 'message': 'ID required for deletion'}, status=400)
        skill = get_object_or_404(Skill, id=id)
        skill.delete()
        return JsonResponse({'status': 'success', 'message': 'Skill entry deleted'})

    if id:
        skill = get_object_or_404(Skill, id=id)
        form = SkillForm(request.POST, instance=skill)
    else:
        form = SkillForm(request.POST)

    if form.is_valid():
        saved_skill = form.save()
        return JsonResponse({
            'status': 'success',
            'data': {
                'id': saved_skill.id,
                'name': saved_skill.name,
                'category': saved_skill.category,
                'category_display': saved_skill.get_category_display(),
                'proficiency': saved_skill.proficiency,
                'icon': saved_skill.icon
            }
        })
    return JsonResponse({'status': 'error', 'errors': form.errors.get_json_data()}, status=400)


@admin_required
@require_http_methods(['POST', 'DELETE'])
def projects_api(request, id=None):
    """
    Handles Create, Update, and Delete operations for Projects.
    """
    if request.method == 'DELETE':
        if not id:
            return JsonResponse({'status': 'error', 'message': 'ID required for deletion'}, status=400)
        proj = get_object_or_404(Project, id=id)
        proj.delete()
        return JsonResponse({'status': 'success', 'message': 'Project entry deleted'})

    if id:
        proj = get_object_or_404(Project, id=id)
        form = ProjectForm(request.POST, request.FILES, instance=proj)
    else:
        form = ProjectForm(request.POST, request.FILES)

    if form.is_valid():
        saved_proj = form.save()
        return JsonResponse({
            'status': 'success',
            'data': {
                'id': saved_proj.id,
                'title': saved_proj.title,
                'description': saved_proj.description,
                'technologies': saved_proj.technologies,
                'technologies_list': saved_proj.technologies_list,
                'image': saved_proj.image.url if saved_proj.image else '',
                'live_url': saved_proj.live_url or '',
                'github_url': saved_proj.github_url or '',
                'order': saved_proj.order
            }
        })
    return JsonResponse({'status': 'error', 'errors': form.errors.get_json_data()}, status=400)


@admin_required
@require_http_methods(['POST'])
def delete_skill_category_api(request):
    """
    Deletes an entire skill category and all skills inside it.
    """
    try:
        data = json.loads(request.body)
        category = data.get('category')
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    
    if not category:
        return JsonResponse({'status': 'error', 'message': 'Category key required'}, status=400)
        
    deleted_count, _ = Skill.objects.filter(category=category).delete()
    return JsonResponse({
        'status': 'success', 
        'message': f'Deleted category and all {deleted_count} skills.'
    })

