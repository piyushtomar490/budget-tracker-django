from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'category', 'amount', 'date', 'description']
    list_filter = ['type', 'category', 'date']
    search_fields = ['user__username', 'description', 'category']
    date_hierarchy = 'date'
    ordering = ['-date']
