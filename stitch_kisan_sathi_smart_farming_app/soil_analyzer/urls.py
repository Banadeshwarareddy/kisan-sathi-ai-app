from django.urls import path
from . import views

app_name = 'soil_analyzer'

urlpatterns = [
    path('', views.analyzer_home, name='home'),
]
