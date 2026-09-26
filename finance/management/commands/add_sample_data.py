from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from finance.models import Transaction
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Add sample transaction data'

    def handle(self, *args, **options):
        # Get or create a test user
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={'email': 'test@example.com'}
        )
        
        if created:
            user.set_password('testpass123')
            user.save()
            self.stdout.write(self.style.SUCCESS('Created test user: testuser'))
        
        # Add sample transactions - various dates
        sample_data = [
            {
                'title': 'Food',
                'amount': 1.00,
                'transaction_type': 'Expense',
                'category': 'Food',
                'date': datetime(2004, 10, 20).date()
            },
            {
                'title': 'Salary',
                'amount': 50000.00,
                'transaction_type': 'Income',
                'category': 'Salary',
                'date': datetime.now().date()
            },
            {
                'title': 'Groceries',
                'amount': 2500.00,
                'transaction_type': 'Expense',
                'category': 'Food',
                'date': datetime.now().date() - timedelta(days=5)
            },
            {
                'title': 'Rent',
                'amount': 15000.00,
                'transaction_type': 'Expense',
                'category': 'Housing',
                'date': datetime.now().date() - timedelta(days=10)
            },
            {
                'title': 'Transportation',
                'amount': 800.00,
                'transaction_type': 'Expense',
                'category': 'Transport',
                'date': datetime.now().date() - timedelta(days=3)
            }
        ]
        
        for data in sample_data:
            transaction, created = Transaction.objects.get_or_create(
                user=user,
                title=data['title'],
                date=data['date'],
                defaults={
                    'amount': data['amount'],
                    'transaction_type': data['transaction_type'],
                    'category': data['category']
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(
                    f'Added: {data["title"]} - ₹{data["amount"]} on {data["date"]}'
                ))
            else:
                self.stdout.write(self.style.WARNING(
                    f'Already exists: {data["title"]} on {data["date"]}'
                ))
