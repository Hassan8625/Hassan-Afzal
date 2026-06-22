from django.urls import path
from . import views

urlpatterns = [
    path('', views.portfolio_index, name='portfolio_index'),
    
    # Developer Edit Mode authentication
    path('api/auth/login/', views.login_api, name='login_api'),
    path('api/auth/logout/', views.logout_api, name='logout_api'),

    # API endpoints for real-time CRUD operations
    path('api/bio/update/', views.update_bio_api, name='update_bio_api'),
    
    path('api/education/', views.education_api, name='education_api_create'),
    path('api/education/<int:id>/', views.education_api, name='education_api_detail'),
    
    path('api/experience/', views.experience_api, name='experience_api_create'),
    path('api/experience/<int:id>/', views.experience_api, name='experience_api_detail'),
    
    path('api/skills/', views.skills_api, name='skills_api_create'),
    path('api/skills/<int:id>/', views.skills_api, name='skills_api_detail'),
    path('api/skills/delete-category/', views.delete_skill_category_api, name='delete_skill_category_api'),
    
    path('api/projects/', views.projects_api, name='projects_api_create'),
    path('api/projects/<int:id>/', views.projects_api, name='projects_api_detail'),
]
