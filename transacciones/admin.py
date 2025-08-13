from django.contrib import admin
from .models import Categoria, Transaccion, Balance

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'es_predeterminada', 'usuario']
    list_filter = ['tipo', 'es_predeterminada']
    search_fields = ['nombre']

@admin.register(Transaccion)
class TransaccionAdmin(admin.ModelAdmin):
    list_display = ['fecha', 'tipo', 'categoria', 'monto', 'usuario']
    list_filter = ['tipo', 'categoria', 'fecha']
    search_fields = ['descripcion', 'usuario__username']
    date_hierarchy = 'fecha'

@admin.register(Balance)
class BalanceAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'fecha', 'total_ingresos', 'total_gastos', 'balance']
    list_filter = ['fecha']
    search_fields = ['usuario__username']
    date_hierarchy = 'fecha'