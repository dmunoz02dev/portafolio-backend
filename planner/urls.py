
from django.urls import path
from .views import generate_plan_view

urlpatterns = [
    path('', generate_plan_view, name='generate_plan'),
]
