from django.urls import path
from . import views
urlpatterns = [
    # Route directly to your unified function layout block
    path('download/<int:course_id>/', views.download_certificate, name='download_certificate'),
]