from django.urls import path
from . import views

app_name = 'tracker'

urlpatterns = [
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('', views.dashboard_view, name='dashboard'),

    # Transactions
    path('transactions/', views.transaction_list_view, name='transaction_list'),
    path('transactions/add/', views.add_transaction_view, name='add_transaction'),
    path('transactions/<int:pk>/edit/', views.edit_transaction_view, name='edit_transaction'),
    path('transactions/<int:pk>/delete/', views.delete_transaction_view, name='delete_transaction'),

    # Reports & Profile
    path('report/', views.monthly_report_view, name='monthly_report'),
    path('profile/', views.profile_view, name='profile'),
]
