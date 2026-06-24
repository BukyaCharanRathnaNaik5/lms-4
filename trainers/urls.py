from django.urls import path
from .views import TrainerLoginView, TrainerDashboardView, TrainerLogoutView
app_name = 'trainers'  # Explicitly add the namespace block back at the top!

urlpatterns = [
    # Change the name to 'trainer_login' so portal_select.html can find it!
    path('login/', TrainerLoginView.as_view(), name='trainer_login'),
    path('logout/', TrainerLogoutView.as_view(), name='trainer_logout'),
    # Change the name to 'trainer_dashboard' to match your get_success_url() redirect
    path('dashboard/', TrainerDashboardView.as_view(), name='trainer_dashboard'),
]