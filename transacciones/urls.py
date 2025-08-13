from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('nueva/', views.nueva_transaccion, name='nueva_transaccion'),
    path('lista/', views.lista_transacciones, name='lista_transacciones'),
    path('editar/<int:pk>/', views.editar_transaccion, name='editar_transaccion'),
    path('eliminar/<int:pk>/', views.eliminar_transaccion, name='eliminar_transaccion'),
]