from django.urls import path
from . import views

urlpatterns = [
    path('mensual/', views.reporte_mensual, name='reporte_mensual'),
    path('anual/', views.reporte_anual, name='reporte_anual'),
    path('exportar/', views.exportar_excel, name='exportar_excel'),
]