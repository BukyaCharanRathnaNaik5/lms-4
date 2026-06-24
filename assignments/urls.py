from django.urls import path
from . import views

urlpatterns = [
    # Placeholder paths for trainer uploads and student solution drop-boxes
    path('upload/', views.upload_assignment, name='upload_assignment'),
    path('submit/<int:assignment_id>/', views.submit_solution, name='submit_solution'),
]