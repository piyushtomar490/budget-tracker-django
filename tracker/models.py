from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Category(models.TextChoices):
    FOOD = 'Food', 'Food & Dining'
    TRAVEL = 'Travel', 'Travel & Transport'
    BILLS = 'Bills', 'Bills & Utilities'
    SHOPPING = 'Shopping', 'Shopping'
    HEALTH = 'Health', 'Health & Medical'
    ENTERTAINMENT = 'Entertainment', 'Entertainment'
    SALARY = 'Salary', 'Salary'
    FREELANCE = 'Freelance', 'Freelance'
    INVESTMENT = 'Investment', 'Investment Returns'
    EDUCATION = 'Education', 'Education'
    OTHER = 'Other', 'Other'


class TransactionType(models.TextChoices):
    INCOME = 'income', 'Income'
    EXPENSE = 'expense', 'Expense'


class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=TransactionType.choices)
    category = models.CharField(max_length=20, choices=Category.choices)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.user.username} | {self.type} | {self.amount} | {self.category}"

    @property
    def is_income(self):
        return self.type == TransactionType.INCOME

    @property
    def is_expense(self):
        return self.type == TransactionType.EXPENSE
