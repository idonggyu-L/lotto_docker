from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('buy/', views.buy, name='buy'),
    path('check/', views.check, name='check'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('mytickets/', views.mytickets, name='mytickets'),
    path('draw/', views.draw_lottery, name='draw_lottery'),
    path('accounts/logout/', views.custom_logout, name='logout'),
]

