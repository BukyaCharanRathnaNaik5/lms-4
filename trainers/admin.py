from django.contrib import admin
from .models import Trainer  # Import your Trainer model

@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    """
    Configures how the Trainer table is displayed and managed 
    inside the Django Admin panel.
    """
    list_display = ('name', 'email', 'specialization', 'user')
    search_fields = ('name', 'email', 'specialization')