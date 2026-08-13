from django.db import models
from django.contrib.auth.models import User

class Student(models.Model):
    # This links the student to Django's core User system
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Your custom fields
    mobile = models.CharField(
        max_length=15,
        help_text="Enter primary contact number (e.g., +1234567890)."
    )
    
    # FIX: By using the string reference 'courses.Batch', you can remove the import from Line 3 entirely!
    batch = models.ForeignKey(
        'courses.Batch',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Establish a One-to-Many relationship pointing to the Batch table"
    )

    # --- CRITICAL FIX FOR YOUR DASHBOARD ---
    # Your views.py uses: Student.objects.filter(enrolled_courses__in=trainer_courses)
    # This requires a ManyToManyField named exactly 'enrolled_courses' linking to the Course model.
    enrolled_courses = models.ManyToManyField(
        'courses.Course',
        blank=True,
        related_name='student_enrollments',
        help_text="Select the courses this student is enrolled in."
    )

    def __str__(self):
        # Checks if a batch link exists safely
        if self.batch:
            return f"{self.user.username} - {self.batch.batch_name}"
        return self.user.username