from django.urls import path
from . import views

app_name = 'budget'

urlpatterns = [
    path('set/', views.set_budget, name='set_budget'),
    path('<int:pk>/delete/', views.delete_budget, name='delete_budget'),
]