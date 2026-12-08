from django.db import models
from django.contrib.auth.models import User


class Budget(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    month = models.DateField()

    def __str__(self):
        return f"{self.user.username} - {self.amount}"