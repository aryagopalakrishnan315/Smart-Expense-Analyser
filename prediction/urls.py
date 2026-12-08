from django.urls import path
from . import views

app_name = 'prediction'

urlpatterns = [
    path('', views.prediction_dashboard, name='dashboard'),
    path('apply-budget/', views.apply_recommended_budget, name='apply_budget'),
]
