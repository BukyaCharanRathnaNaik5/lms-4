from django.db import models

class Attendance(models.Model):
    # Choice options for the tracking status matrix
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    ]

    # Links back to our existing Student configuration profile
    student = models.ForeignKey(
        'students.Student', 
        on_delete=models.CASCADE, 
        related_name='attendance_records'
    )
    
    # Track the calendar date and the daily tracking status mark
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        # Prevents logging the same student multiple times on the exact same calendar day
        unique_together = ('student', 'date')

    def __str__(self):
        return f"{self.student.user.username} - {self.date} - {self.status}"