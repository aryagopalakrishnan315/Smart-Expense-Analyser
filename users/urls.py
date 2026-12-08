from django.urls import path
from . import views

urlpatterns = [
    path('', views.register, name='register'),
    path('register/', views.register, name='register_alt'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]
