from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum

from .models import Transaction
from .serializers import TransactionSerializer


class TransactionViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Transactions.
    Supports: list, create, retrieve, update, partial_update, destroy.
    Filter: ?type=income|expense  ?category=Food  ?date_from=YYYY-MM-DD  ?date_to=YYYY-MM-DD
    Search: ?search=<term>
    """
    serializer_class = TransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['type', 'category', 'date']
    search_fields = ['description', 'category']
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user)
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Return income/expense totals and balance."""
        qs = self.get_queryset()
        total_income = qs.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
        total_expense = qs.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
        return Response({
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'balance': float(total_income - total_expense),
            'transaction_count': qs.count(),
        })
