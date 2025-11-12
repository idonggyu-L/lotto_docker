from django.urls import path
from . import signup_views

urlpatterns = [
    path('', signup_views.signup, name='signup'),
]
