from django.db import models
from django.contrib.auth.models import User

class Transaction(models.Model):
  TRANSACTION_TYPES = [
    ('Income', 'Income'),
    ('Expense', 'Expense')
  ]
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  title = models.CharField(max_length=255)
  amount = models.DecimalField(max_digits=10, decimal_places=2)
  transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
  date = models.DateField()
  category = models.CharField(max_length=255)

  def __str__(self):
    return self.title

class Goal(models.Model):
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  name = models.CharField(max_length=100)
  target_amount = models.DecimalField(max_digits=10, decimal_places=2)
  deadline = models.DateField()

  def __str__(self):
    return self.name

class RecurringExpense(models.Model):
  FREQUENCY_CHOICES = [
    ('daily', 'Daily'),
    ('weekly', 'Weekly'),
    ('monthly', 'Monthly'),
    ('yearly', 'Yearly')
  ]
  
  user = models.ForeignKey(User, on_delete=models.CASCADE)
  title = models.CharField(max_length=255)
  amount = models.DecimalField(max_digits=10, decimal_places=2)
  category = models.CharField(max_length=255)
  frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES)
  start_date = models.DateField()
  end_date = models.DateField(null=True, blank=True)
  is_active = models.BooleanField(default=True)
  last_generated = models.DateField(null=True, blank=True)
  
  def __str__(self):
    return f"{self.title} - {self.frequency}"