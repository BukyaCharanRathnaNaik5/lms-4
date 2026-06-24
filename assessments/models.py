from django.db import models

class Quiz(models.Model):
    """
    Groups evaluation modules under specific courses.
    """
    course = models.ForeignKey(
        'courses.Course', 
        on_delete=models.CASCADE, 
        related_name='quizzes'
    )
    title = models.CharField(max_length=200)
    passing_score = models.IntegerField(default=60, help_text="Percentage required to pass (e.g., 60)") 

    def __str__(self):
        return f"{self.course.course_name} - {self.title}"


class Question(models.Model):
    """
    Stores Multiple Choice Questions (MCQs) linked to a parent quiz.
    """
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    
    # Options fields for multiple-choice layouts
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    
    # Designates the right option field selection
    CORRECT_ANSWER_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]
    correct_answer = models.CharField(max_length=1, choices=CORRECT_ANSWER_CHOICES)

    def __str__(self):
        return f"{self.quiz.title} - {self.question_text[:50]}"


class QuizAttempt(models.Model):
    """
    Logs and grades an individual student's test submission.
    """
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE)
    score = models.FloatField(help_text="Calculated percentage score") 
    is_passed = models.BooleanField(default=False) 
    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.quiz.title} ({self.score}%)"