from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from finance.models import Transaction, Goal, RecurringExpense

class RegisterForm(UserCreationForm):
  email = forms.EmailField()
  class Meta:
    model = User
    fields = ['username', 'email', 'password1', 'password2']

class TransactionForm(forms.ModelForm):
  class Meta:
    model = Transaction
    fields = ['title', 'amount', 'transaction_type', 'date', 'category']

class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['name', 'target_amount', 'deadline']

class RecurringExpenseForm(forms.ModelForm):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = RecurringExpense
        fields = ['title', 'amount', 'category', 'frequency', 'start_date', 'end_date']