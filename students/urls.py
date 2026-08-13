
from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    # Update this line to point to your actual view function name
    path('register/', views.student_auth_handler, name='student_register'),
    path('auth/', views.student_auth_handler, name='auth_handler'),
    path('logout/', views.logout_view, name='logout'),
]