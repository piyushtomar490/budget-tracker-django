from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import date
import json

from .models import Transaction, TransactionType, Category
from .forms import RegisterForm, LoginForm, TransactionForm, TransactionFilterForm


# ─── Auth Views ───────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('tracker:dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('tracker:dashboard')
    else:
        form = RegisterForm()
    return render(request, 'tracker/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('tracker:dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'tracker:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'tracker/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('tracker:login')


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    user = request.user
    transactions = Transaction.objects.filter(user=user)

    # Totals
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense

    # Overspending alert
    overspending = balance < 0

    # Recent transactions (last 6)
    recent_transactions = transactions[:6]

    # Expense distribution by category (for pie chart)
    expense_by_category = {}
    expense_qs = transactions.filter(type='expense').values('category').annotate(total=Sum('amount'))
    for item in expense_qs:
        expense_by_category[item['category']] = float(item['total'])

    # Monthly summary for current year (for bar chart)
    current_year = timezone.now().year
    monthly_income = [0] * 12
    monthly_expense = [0] * 12

    for t in transactions.filter(date__year=current_year):
        idx = t.date.month - 1
        if t.type == 'income':
            monthly_income[idx] += float(t.amount)
        else:
            monthly_expense[idx] += float(t.amount)

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'overspending': overspending,
        'recent_transactions': recent_transactions,
        'expense_by_category': json.dumps(expense_by_category),
        'monthly_income': json.dumps(monthly_income),
        'monthly_expense': json.dumps(monthly_expense),
        'current_year': current_year,
    }
    return render(request, 'tracker/dashboard.html', context)


# ─── Transaction Views ────────────────────────────────────────────────────────

@login_required
def transaction_list_view(request):
    transactions = Transaction.objects.filter(user=request.user)
    filter_form = TransactionFilterForm(request.GET)

    if filter_form.is_valid():
        search = filter_form.cleaned_data.get('search')
        type_filter = filter_form.cleaned_data.get('type')
        category_filter = filter_form.cleaned_data.get('category')
        date_from = filter_form.cleaned_data.get('date_from')
        date_to = filter_form.cleaned_data.get('date_to')
        month = filter_form.cleaned_data.get('month')
        year = filter_form.cleaned_data.get('year')

        if search:
            transactions = transactions.filter(
                Q(description__icontains=search) |
                Q(category__icontains=search) |
                Q(amount__icontains=search)
            )
        if type_filter:
            transactions = transactions.filter(type=type_filter)
        if category_filter:
            transactions = transactions.filter(category=category_filter)
        if date_from:
            transactions = transactions.filter(date__gte=date_from)
        if date_to:
            transactions = transactions.filter(date__lte=date_to)
        if month:
            transactions = transactions.filter(date__month=int(month))
        if year:
            transactions = transactions.filter(date__year=year)

    # Totals after filtering
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0

    # Pagination
    paginator = Paginator(transactions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': total_income - total_expense,
        'total_count': transactions.count(),
    }
    return render(request, 'tracker/transaction_list.html', context)


@login_required
def add_transaction_view(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            messages.success(request, 'Transaction added successfully!')
            return redirect('tracker:transaction_list')
    else:
        form = TransactionForm(initial={'date': date.today()})
    return render(request, 'tracker/add_transaction.html', {'form': form, 'action': 'Add'})


@login_required
def edit_transaction_view(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully!')
            return redirect('tracker:transaction_list')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'tracker/add_transaction.html', {
        'form': form,
        'action': 'Edit',
        'transaction': transaction
    })


@login_required
def delete_transaction_view(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transaction deleted successfully!')
        return redirect('tracker:transaction_list')
    return render(request, 'tracker/delete_confirm.html', {'transaction': transaction})


# ─── Monthly Report ───────────────────────────────────────────────────────────

@login_required
def monthly_report_view(request):
    today = timezone.now()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    transactions = Transaction.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense

    # Category breakdown
    category_breakdown = {}
    for cat, label in Category.choices:
        income = transactions.filter(type='income', category=cat).aggregate(Sum('amount'))['amount__sum'] or 0
        expense = transactions.filter(type='expense', category=cat).aggregate(Sum('amount'))['amount__sum'] or 0
        if income or expense:
            category_breakdown[label] = {
                'income': float(income),
                'expense': float(expense),
                'net': float(income) - float(expense)
            }

    # Day-wise spending for the month (bar chart)
    import calendar
    days_in_month = calendar.monthrange(year, month)[1]
    daily_expense = [0] * days_in_month
    daily_income = [0] * days_in_month
    for t in transactions:
        idx = t.date.day - 1
        if t.type == 'expense':
            daily_expense[idx] += float(t.amount)
        else:
            daily_income[idx] += float(t.amount)

    month_choices = [
        (i, date(2000, i, 1).strftime('%B')) for i in range(1, 13)
    ]
    year_choices = list(range(today.year - 3, today.year + 2))

    context = {
        'transactions': transactions,
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'category_breakdown': category_breakdown,
        'selected_month': month,
        'selected_year': year,
        'month_choices': month_choices,
        'year_choices': year_choices,
        'month_name': date(year, month, 1).strftime('%B'),
        'daily_expense': json.dumps(daily_expense),
        'daily_income': json.dumps(daily_income),
        'days_labels': json.dumps(list(range(1, days_in_month + 1))),
    }
    return render(request, 'tracker/monthly_report.html', context)


# ─── Profile ──────────────────────────────────────────────────────────────────

@login_required
def profile_view(request):
    user = request.user
    transactions = Transaction.objects.filter(user=user)
    total_income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0

    context = {
        'user': user,
        'total_transactions': transactions.count(),
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': total_income - total_expense,
        'member_since': user.date_joined,
    }
    return render(request, 'tracker/profile.html', context)
