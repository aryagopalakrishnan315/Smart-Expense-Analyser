from django.urls import path
from . import views

app_name = 'income'

urlpatterns = [
    path('', views.income_list, name='income_list'),
    path('add/', views.add_income, name='add_income'),
    path('<int:pk>/edit/', views.edit_income, name='edit_income'),
    path('<int:pk>/delete/', views.delete_income, name='delete_income'),
    path('recurring/', views.recurring_income_list, name='recurring_list'),
]