from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from courses import views as course_views  # Explicit alias prevents naming conflicts
from . import views
from trainers.views import TrainerLoginView

urlpatterns = [
    # 1. Central Administration Command Center Panel
    path('admin/', admin.site.urls),
    
    # 2. Main Platform Landing Page (Points directly to your catalog grid layout)
   # Change line 13 to this:
    path('', views.home, name='home'),
    path('portal/', views.portal_select, name='portal_select'),

    # Allow direct access to trainer login page at /login.html
    path('login.html', TrainerLoginView.as_view(), name='trainer_login'),



    # 3. Sub-App Feature Router Modules
    path('courses/', include('courses.urls')),
    path('students/', include('students.urls')),
    path('trainer/', include('trainers.urls')),
    path('attendance/', include('attendance.urls')),
    path('certificates/', include('certificates.urls')),
    path('assignments/', include('assignments.urls')),
    path('assessments/', include('assessments.urls')),
]

# Automatically appends media routing folders so assignment files download cleanly
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)