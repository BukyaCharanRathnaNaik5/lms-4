from django.db import models

class Trainer(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    specialization = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Batch(models.Model):
    batch_name = models.CharField(max_length=100)
    # Adding null=True and blank=True makes these fields optional, bypassing migration warnings
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.batch_name

class Course(models.Model):
    course_name = models.CharField(max_length=200)
    duration = models.CharField(max_length=50)
    
    # FIX: Add null=True, blank=True so Django allows it to be empty safely
    description = models.TextField(null=True, blank=True)
    
    trainer = models.ForeignKey(
        Trainer, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='courses'
    )
    
    enrolled_students = models.ManyToManyField(
        'students.Student', 
        blank=True, 
        related_name='enrolled_courses',
        db_table='course_enrollments'
    )

    def __str__(self):
        return self.course_name
