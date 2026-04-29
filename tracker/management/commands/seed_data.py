from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tracker.models import Transaction
from datetime import date, timedelta
import random
import decimal


class Command(BaseCommand):
    help = 'Seed the database with sample data for testing'

    def handle(self, *args, **options):
        # Create demo user
        user, created = User.objects.get_or_create(
            username='demo',
            defaults={
                'email': 'demo@budgettracker.com',
                'first_name': 'Demo',
                'last_name': 'User',
            }
        )
        if created:
            user.set_password('demo1234!')
            user.save()
            self.stdout.write(self.style.SUCCESS('Created demo user: demo / demo1234!'))
        else:
            self.stdout.write('Demo user already exists.')

        # Clear existing transactions for this user
        Transaction.objects.filter(user=user).delete()

        # Generate 3 months of sample data
        today = date.today()
        transactions = []

        income_data = [
            ('Salary', 'income', 45000),
            ('Freelance', 'income', 8000),
            ('Investment', 'income', 2500),
        ]
        expense_data = [
            ('Food', 'expense', (500, 3000)),
            ('Travel', 'expense', (200, 1500)),
            ('Bills', 'expense', (1000, 5000)),
            ('Shopping', 'expense', (500, 4000)),
            ('Health', 'expense', (200, 2000)),
            ('Entertainment', 'expense', (300, 2000)),
            ('Education', 'expense', (500, 3000)),
        ]

        for month_offset in range(3):
            month_date = today.replace(day=1) - timedelta(days=month_offset * 30)

            # Add income entries
            for cat, t_type, amount in income_data:
                transactions.append(Transaction(
                    user=user,
                    amount=decimal.Decimal(str(amount + random.randint(-2000, 2000))),
                    type=t_type,
                    category=cat,
                    date=month_date.replace(day=random.randint(1, 5)),
                    description=f'{cat} for {month_date.strftime("%B %Y")}',
                ))

            # Add expense entries
            for cat, t_type, (min_amt, max_amt) in expense_data:
                for _ in range(random.randint(2, 4)):
                    day = random.randint(1, 28)
                    try:
                        tx_date = month_date.replace(day=day)
                    except ValueError:
                        tx_date = month_date
                    transactions.append(Transaction(
                        user=user,
                        amount=decimal.Decimal(str(random.randint(min_amt, max_amt))),
                        type=t_type,
                        category=cat,
                        date=tx_date,
                        description=f'{cat} expense',
                    ))

        Transaction.objects.bulk_create(transactions)
        self.stdout.write(self.style.SUCCESS(
            f'Created {len(transactions)} sample transactions for user "demo".'
        ))
        self.stdout.write(self.style.WARNING(
            'Login: username=demo  password=demo1234!'
        ))
