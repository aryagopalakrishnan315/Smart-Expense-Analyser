from django.db import models
from django.contrib.auth.models import User


class Income(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    source = models.CharField(max_length=100)
    date = models.DateField()
    description = models.TextField(blank=True)
    is_recurring = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.source} - ₹{self.amount}"


class RecurringIncome(models.Model):
    FREQUENCY_CHOICES = [
        ('monthly', 'Monthly'),
        ('biweekly', 'Bi-Weekly'),
        ('weekly', 'Weekly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    source = models.CharField(max_length=100, default='Salary')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='monthly')
    credit_day = models.PositiveSmallIntegerField(
        default=1,
        help_text="Day of month when income is credited (1-31)"
    )
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, default="Fixed monthly recurring income")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.source} (₹{self.amount})"

