from django.db import models
from django.contrib.auth.models import User  # <-- Add this import

class Trainer(models.Model):
    """
    Database model representing a Trainer in the Training Institute LMS.
    Maps directly to the Trainer Table schema design.
    """
    # Links this trainer profile directly to a standard Django User account
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='trainer_profile', null=True, blank=True)
    
    name = models.CharField(
        max_length=100,
        help_text="Enter the trainer's full name."
    )
    
    email = models.EmailField(
        max_length=254,
        unique=True,
        help_text="Enter a unique electronic mail address for the trainer."
    )
    
    specialization = models.CharField(
        max_length=200,
        help_text="Enter areas of expertise (e.g., Python Django, UI/UX Design, Data Analytics)."
    )

    def __str__(self):
        """
        Returns a human-readable string representation of the Trainer object.
        """
        return f"{self.name} ({self.specialization})"

# LMS 3/trainers/models.py

class Note(models.Model):
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    file = models.FileField(upload_to='trainer_notes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title