from django.db import models

STATUS_CHOICES = [
    ('Married', 'Married'),
    ('Single', 'Single'),
    ('Divorce', 'Divorce'),
    ('Dating', 'Dating'),
]

OCCUPATION_CHOICES = [
    ('Student', 'Student'),
    ('Worker', 'Worker'),
]

QUESTION_TYPE_CHOICES = [
    ('Text', 'Text'),
    ('Audio', 'Audio'),
]

class Registrant(models.Model):
    title = models.CharField(max_length=10)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    contact = models.CharField(max_length=20)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    occupation = models.CharField(max_length=10, choices=OCCUPATION_CHOICES)
    
    # Conditional fields
    institution = models.CharField(max_length=100, blank=True, null=True)
    level = models.CharField(max_length=50, blank=True, null=True)
    profession = models.CharField(max_length=100, blank=True, null=True)
    
    # Question
    question_type = models.CharField(max_length=5, choices=QUESTION_TYPE_CHOICES)
    question_text = models.TextField(blank=True, null=True)
    question_audio = models.FileField(upload_to='questions/', blank=True, null=True)
    
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} {self.first_name} {self.last_name}"