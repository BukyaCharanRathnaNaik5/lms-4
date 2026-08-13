from django.db import models
from django.contrib.auth.models import User

class Assignment(models.Model):
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name="assignments", null=True, blank=True)
    # If related_name="assignments" is there, you MUST use s.assignments.all()
    """
    Table tracking project tasks published by trainers.
    """
    course = models.ForeignKey(
        'courses.Course', 
        on_delete=models.CASCADE, 
        related_name='assignments'
    )
    title = models.CharField(max_length=200) 
    description = models.TextField(null=True, blank=True) 
    file_brief = models.FileField(upload_to='assignment_briefs/', help_text="Upload task PDF/Doc")
    due_date = models.DateTimeField() 
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course.course_name} - {self.title}"


class AssignmentSubmission(models.Model):
    """
    Table capturing digital student homework submissions.
    """
    assignment = models.ForeignKey(
        Assignment, 
        on_delete=models.CASCADE, 
        related_name='submissions'
    )
    student = models.ForeignKey(
        'students.Student', 
        on_delete=models.CASCADE, 
        related_name='submissions'
    )
    file_submission = models.FileField(upload_to='student_submissions/')
    submitted_at = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(null=True, blank=True, help_text="Notes to the instructor")

    class Meta:
        # Guarantees a student can only submit one file per assignment brief
        unique_together = ('assignment', 'student')

    def __str__(self):
        return f"{self.student.user.username} - {self.assignment.title}"