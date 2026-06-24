from django.urls import path
from courses import views as course_views  # <-- Import from courses instead!

urlpatterns = [
    # Route directly to your unified function layout block
    path('download/<int:course_id>/', course_views.generate_certificate, name='download_certificate'),
]