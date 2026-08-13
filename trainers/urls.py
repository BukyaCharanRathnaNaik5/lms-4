from django.urls import path
from django.views.generic import TemplateView
from .views import TrainerLoginView, TrainerDashboardView, TrainerLogoutView
from . import views
app_name = 'trainers'

urlpatterns = [
    path('login/', TrainerLoginView.as_view(), name='trainer_login'),
    path('logout/', TrainerLogoutView.as_view(), name='trainer_logout'),
    path('dashboard/', TrainerDashboardView.as_view(), name='trainer_dashboard'),
    
    # --- ADDED: Placeholder URLs for Sidebar Navigation ---
    # These prevent "NoReverseMatch" errors when clicking sidebar links.
    # You can replace 'trainers/coming_soon.html' with actual templates as you build these pages.
    path('attendance/', TemplateView.as_view(template_name='trainers/coming_soon.html'), name='attendance'),
    path('assignments/', TemplateView.as_view(template_name='trainers/coming_soon.html'), name='assignments'),
    path('assessments/', TemplateView.as_view(template_name='trainers/coming_soon.html'), name='assessments'),
    path('upload-notes/', TemplateView.as_view(template_name='trainers/coming_soon.html'), name='upload_notes'),
    path('performance/', views.performance_view, name='performance_dashboard'),
   
    path('performance/<int:student_id>/', views.student_detail_view, name='student_detail'),
]
    
