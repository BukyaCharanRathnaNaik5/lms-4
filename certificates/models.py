import uuid
from django.db import models

class GeneratedCertificate(models.Model):
    """
    Main certificate database ledger tracking graduation credentials.
    """
    # Use string references to completely sidestep circular import dependencies
    student = models.ForeignKey(
        'students.Student', 
        on_delete=models.CASCADE, 
        related_name='earned_certificates'
    )
    course = models.ForeignKey(
        'courses.Course', 
        on_delete=models.CASCADE, 
        related_name='issued_certificates'
    )
    issued_at = models.DateTimeField(auto_now_add=True)
    certificate_uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    def __str__(self):
        return f"{self.student.user.username} - {self.course.course_name}"