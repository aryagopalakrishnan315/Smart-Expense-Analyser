from django.urls import path
from . import views

urlpatterns = [
    path('', views.financial_report, name='financial_report'),
     path('pdf/', views.financial_report_pdf, name='financial_report_pdf'),
     path('excel/', views.financial_report_excel, name='financial_report_excel'),
]