from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile', 'batch')
    search_fields = ('user__username', 'user__first_name', 'user__email')
    list_filter = ('batch', 'enrolled_courses')
    # This creates a user-friendly dual-list box for assigning multiple courses
    filter_horizontal = ('enrolled_courses',) 