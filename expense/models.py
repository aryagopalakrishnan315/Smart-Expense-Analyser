from django.db import models

from django.contrib.auth.models import User


class Expense(models.Model):

    CATEGORY_CHOICES = [
        ('food', 'Food'),
        ('travel', 'Travel'),
        ('shopping', 'Shopping'),
        ('bills', 'Bills'),
        ('education', 'Education'),
        ('health', 'Health'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    date = models.DateField()

    description = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.amount}"