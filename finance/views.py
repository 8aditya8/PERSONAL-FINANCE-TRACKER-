from django.shortcuts import render, redirect, HttpResponse
from django.views import View
from finance.forms import RegisterForm, TransactionForm, GoalForm, RecurringExpenseForm
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, csrf_exempt
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.forms.models import model_to_dict
from .models import Transaction, Goal, RecurringExpense
from django.db.models import Sum
from .admin import TransactionResource
from datetime import datetime
from django.contrib import messages

class RegisterView(View):
  def get(self, request, *args, **kwargs):
    form = RegisterForm()
    return render(request, 'finance/register.html', {'form':form})
  
  def post(self, request, *args, **kwargs):
    form = RegisterForm(request.POST)
    if form.is_valid():
      user = form.save()
      login(request, user)
      messages.success(request, 'Account created successfully!')
      return redirect('dashboard')
    return render(request, 'finance/register.html', {'form':form})

class LogoutView(LoginRequiredMixin, View):
  """Secure logout endpoint with right-aligned highlighted button."""
  @method_decorator(csrf_protect)
  def post(self, request, *args, **kwargs):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')
  
  def get(self, request, *args, **kwargs):
    return redirect('dashboard')

class DashboardView(LoginRequiredMixin, View):
  def get(self, request, *args, **kwargs):
    transactions = Transaction.objects.filter(user = request.user)
    goals = Goal.objects.filter(user = request.user)

    # Calculate total income and expenses
    total_income = Transaction.objects.filter(user = request.user, transaction_type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
    # Get current month and year for filtering
    current_year = datetime.now().year
    current_month = datetime.now().month

    total_expense = Transaction.objects.filter(user = request.user, transaction_type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0
    # Calculate total income and expenses for the current month
    total_income = Transaction.objects.filter(
        user=request.user, 
        transaction_type='Income',
        date__year=current_year,
        date__month=current_month
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    total_expense = Transaction.objects.filter(
        user=request.user, 
        transaction_type='Expense',
        date__year=current_year,
        date__month=current_month
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    net_savings = total_income - total_expense

    remaining_savings = net_savings
    remaining_savings = net_savings # This is now monthly net savings

    goal_progress = []
    for goal in goals:
      if remaining_savings >= goal.target_amount:
        goal_progress.append({'goal':goal, 'progress': 100})
        remaining_savings -= goal.target_amount
      elif remaining_savings > 0:
        progress = (remaining_savings / goal.target_amount) * 100
        goal_progress.append({'goal': goal, 'progress': progress})
        remaining_savings = 0
      else:
        goal_progress.append({'goal': goal, 'progress': 0})

    context = {
      'transactions': transactions,
      'total_income': total_income,
      'total_expense': total_expense,
      'net_savings': net_savings,
      'goal_progress': goal_progress,
    }
    return render(request, 'finance/dashboard.html', context)
  
class TransactionCreateView(LoginRequiredMixin, View):
  def get(self, request, *args, **kwargs):
    form = TransactionForm()
    return render(request, 'finance/transaction_form.html', {'form':form})
  
  def post(self, request, *args, **kwargs):
    form = TransactionForm(request.POST)
    if form.is_valid():
      transaction = form.save(commit=False)
      transaction.user = request.user
      transaction.save()
      # For AJAX requests, return success indicator
      if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or 'modal' in request.GET:
        return render(request, 'finance/transaction_form.html', {'form': form, 'success': True})
      messages.success(request, 'Transaction added successfully!')
      return redirect('dashboard')
    return render(request, 'finance/transaction_form.html', {'form':form})
  
class TransactionListView(LoginRequiredMixin, View):
  def get(self, request, *args, **kwargs):
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    
    # Apply filters
    transaction_type = request.GET.get('type', '').strip()
    category = request.GET.get('category', '').strip()
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    last_month = request.GET.get('last_month', '').strip()
    
    filters = {}
    
    # Type filter
    if transaction_type:
      transactions = transactions.filter(transaction_type=transaction_type)
      filters['type'] = transaction_type
    
    # Category filter
    if category:
      transactions = transactions.filter(category__icontains=category)
      filters['category'] = category
    
    # Start date filter
    if start_date:
      try:
        transactions = transactions.filter(date__gte=start_date)
        filters['start_date'] = start_date
      except:
        pass
    
    # End date filter
    if end_date:
      try:
        transactions = transactions.filter(date__lte=end_date)
        filters['end_date'] = end_date
      except:
        pass
    
    # Last 30 days filter (1 Month)
    if last_month in ['1', 'true', 'True', 'on']:
      from datetime import timedelta
      thirty_days_ago = datetime.now().date() - timedelta(days=30)
      transactions = transactions.filter(date__gte=thirty_days_ago)
      filters['last_month'] = '1'
    
    return render(request, 'finance/transaction_list.html', {
      'transactions': transactions,
      'filters': filters
    })

@login_required
@csrf_exempt
def transaction_delete(request, pk):
  if request.method == 'POST':
    transaction = Transaction.objects.filter(id=pk, user=request.user).first()
    if transaction:
      transaction.delete()
      return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=404)
  return JsonResponse({'error': 'Method not allowed'}, status=405)
  
class GoalCreateView(LoginRequiredMixin, View):
  def get(self, request, *args, **kwargs):
    form = GoalForm()
    return render(request, 'finance/goal_form.html', {'form':form})
  
  def post(self, request, *args, **kwargs):
    form = GoalForm(request.POST)
    if form.is_valid():
      goal = form.save(commit=False)
      goal.user = request.user
      goal.save()
      # For AJAX requests, return success indicator
      if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or 'modal' in request.GET:
        return render(request, 'finance/goal_form.html', {'form': form, 'success': True})
      messages.success(request, 'Goal created successfully!')
      return redirect('dashboard')
    return render(request, 'finance/goal_form.html', {'form':form})
  
def export_transactions(request):
  user_transactions = Transaction.objects.filter(user = request.user)

  transactions_resource = TransactionResource()
  dataset = transactions_resource.export(queryset=user_transactions)

  excel_data = dataset.export('xlsx')

  # Create an HttpResponse with the correct MIME type for an Excel file
  response = HttpResponse(excel_data, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

  # Set the header for downloading the file
  response['Content-Disposition'] = 'attachment; filename=transactions_report.xlsx'
  return response

@login_required
@require_http_methods(['GET', 'POST'])
def api_transactions(request):
  if request.method == 'GET':
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    data = [model_to_dict(t, fields=['id', 'title', 'amount', 'transaction_type', 'date', 'category']) for t in transactions]
    return JsonResponse({'transactions': data})

  # POST -> create
  payload = request.POST.dict() or {}
  form = TransactionForm(payload)
  if form.is_valid():
    tr = form.save(commit=False)
    tr.user = request.user
    tr.save()
    return JsonResponse({'transaction': model_to_dict(tr)}, status=201)
  return JsonResponse({'errors': form.errors}, status=400)


@login_required
@require_http_methods(['GET', 'POST'])
def api_goals(request):
  if request.method == 'GET':
    goals = Goal.objects.filter(user=request.user).order_by('-deadline')
    data = [model_to_dict(g, fields=['id', 'name', 'target_amount', 'deadline']) for g in goals]
    return JsonResponse({'goals': data})

  payload = request.POST.dict() or {}
  form = GoalForm(payload)
  if form.is_valid():
    g = form.save(commit=False)
    g.user = request.user
    g.save()
    return JsonResponse({'goal': model_to_dict(g)}, status=201)
  return JsonResponse({'errors': form.errors}, status=400)

class RecurringExpenseCreateView(LoginRequiredMixin, View):
  def get(self, request, *args, **kwargs):
    form = RecurringExpenseForm()
    return render(request, 'finance/recurring_form.html', {'form': form})
  
  def post(self, request, *args, **kwargs):
    form = RecurringExpenseForm(request.POST)
    if form.is_valid():
      recurring = form.save(commit=False)
      recurring.user = request.user
      recurring.save()
      if 'modal' in request.GET:
        return JsonResponse({'success': True})
      messages.success(request, 'Recurring expense added successfully!')
      return redirect('dashboard')
    if 'modal' in request.GET:
      return JsonResponse({'success': False, 'errors': form.errors})
    return render(request, 'finance/recurring_form.html', {'form': form})

class RecurringExpenseListView(LoginRequiredMixin, View):
  def get(self, request, *args, **kwargs):
    recurring_expenses = RecurringExpense.objects.filter(user=request.user).order_by('-start_date')
    return render(request, 'finance/recurring_list.html', {'recurring_expenses': recurring_expenses})

@login_required
@csrf_exempt
def recurring_toggle(request, pk):
  if request.method == 'POST':
    recurring = RecurringExpense.objects.filter(id=pk, user=request.user).first()
    if recurring:
      recurring.is_active = not recurring.is_active
      recurring.save()
      return JsonResponse({'success': True, 'is_active': recurring.is_active})
    return JsonResponse({'success': False}, status=404)
  return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
@csrf_exempt
def recurring_delete(request, pk):
  if request.method == 'POST':
    recurring = RecurringExpense.objects.filter(id=pk, user=request.user).first()
    if recurring:
      recurring.delete()
      return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=404)
  return JsonResponse({'error': 'Method not allowed'}, status=405)

