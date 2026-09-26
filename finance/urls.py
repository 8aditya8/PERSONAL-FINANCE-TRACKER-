from django.urls import path
from finance.views import (
    RegisterView,
    LogoutView,
    DashboardView,
    TransactionCreateView,
    TransactionListView,
    transaction_delete,
    GoalCreateView,
    RecurringExpenseCreateView,
    RecurringExpenseListView,
    recurring_toggle,
    recurring_delete,
    export_transactions,
    api_transactions,
    api_goals,
)

urlpatterns = [
  path('register/', RegisterView.as_view(), name="register"),
  path('logout/', LogoutView.as_view(), name='logout'),
  path('', DashboardView.as_view(), name="dashboard"),
  path('transaction/add/', TransactionCreateView.as_view(), name='transaction_add'),
  path('transactions/', TransactionListView.as_view(), name='transaction_list'),
  path('transaction/delete/<int:pk>/', transaction_delete, name='transaction_delete'),
  path('goal/add/', GoalCreateView.as_view(), name='goal_add'),
  path('recurring/add/', RecurringExpenseCreateView.as_view(), name='recurring_add'),
  path('recurring/', RecurringExpenseListView.as_view(), name='recurring_list'),
  path('recurring/toggle/<int:pk>/', recurring_toggle, name='recurring_toggle'),
  path('recurring/delete/<int:pk>/', recurring_delete, name='recurring_delete'),
  path('generate-report/', export_transactions, name='export_transactions'),

  # Simple JSON API endpoints
  path('api/transactions/', api_transactions, name='api_transactions'),
  path('api/goals/', api_goals, name='api_goals'),
]