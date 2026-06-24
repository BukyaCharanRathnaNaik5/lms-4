from django.urls import path
from . import views

urlpatterns = [
    # 1. Course Catalog (e.g., /courses/)
    path('', views.course_list, name='course_list'),
    
    # 2. Individual Course Detail (e.g., /courses/5/)
    path('<int:course_id>/', views.course_detail, name='course_detail'),
    
    # 3. Personal Student Dashboard for Enrolled Courses (e.g., /courses/my-courses/)
    path('my-courses/', views.my_courses, name='my_courses'),
    
    # 4. The Hidden Action Endpoint that registers an enrollment click
    path('<int:course_id>/enroll/', views.enroll_in_course, name='enroll_in_course'),
    # Inside courses/urls.py
    path('<slug:course_name>/', views.course_detail, name='course_detail'),
]