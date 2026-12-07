from django.urls import path
from . import views

urlpatterns = [
    path('request/', views.request_pickup, name='request_pickup'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('collector/', views.collector_dashboard, name='collector_dashboard'),
    path('collector/complete/<int:pk>/', views.mark_completed, name='mark_completed'),
]