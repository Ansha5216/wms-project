from django.urls import path
from . import views

urlpatterns = [
    path('request/', views.request_movement, name='request_movement'),
    path('pending/', views.pending_movements, name='pending_movements'),
    path('approve/<int:id>/', views.approve_movement, name='approve_movement'),
    path('reject/<int:id>/', views.reject_movement, name='reject_movement'),
    path('history/', views.movement_history, name='movement_history'),
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
    path('reports/inventory/download/', views.download_inventory_csv, name="download_inventory"),
    path('reports/movements/download/', views.download_movement_csv, name="download_movements"),
    
    
    
]


    

