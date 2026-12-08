from django.db import models
from django.contrib.auth.models import User


CATEGORY_CHOICES = [
    ('student', 'Student'),
    ('employee', 'Employee'),
    ('business', 'Business'),
    ('self_employed', 'Self-employed'),
    ('other', 'Other'),
]


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    def __str__(self):
        return self.user.username