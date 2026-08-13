from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # 1. Course Catalog (e.g., /courses/)
    path('', views.course_list, name='course_list'),
    
    # 2. Personal Student Dashboard for Enrolled Courses (e.g., /courses/my-courses/)
    path('my-courses/', views.my_courses, name='my_courses'),
    
    # 3. Individual Course Detail using slug (e.g., /courses/pythonfordatascience/)
    path('<slug:course_name>/', views.course_detail, name='course_detail'),
    
    # 4. Enrollment handler with login redirect using course name (e.g., /courses/enroll/pythonfordatascience/)
    path('enroll/<slug:course_name>/', views.enroll_with_login, name='enroll_with_login'),
    
    # 5. The Hidden Action Endpoint that registers an enrollment click
    path('<int:course_id>/enroll/', views.enroll_in_course, name='enroll_in_course'),
]