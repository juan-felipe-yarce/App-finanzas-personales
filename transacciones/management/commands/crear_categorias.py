from django.core.management.base import BaseCommand
from transacciones.models import Categoria

class Command(BaseCommand):
    help = 'Crea categorías predeterminadas'

    def handle(self, *args, **kwargs):
        categorias_gastos = [
            {'nombre': 'Alimentación', 'icono': 'fa-utensils', 'color': '#FF6B6B'},
            {'nombre': 'Transporte', 'icono': 'fa-car', 'color': '#4ECDC4'},
            {'nombre': 'Servicios', 'icono': 'fa-file-invoice', 'color': '#45B7D1'},
            {'nombre': 'Salud', 'icono': 'fa-heartbeat', 'color': '#96CEB4'},
            {'nombre': 'Entretenimiento', 'icono': 'fa-gamepad', 'color': '#FECA57'},
            {'nombre': 'Educación', 'icono': 'fa-graduation-cap', 'color': '#48DBFB'},
            {'nombre': 'Ropa', 'icono': 'fa-tshirt', 'color': '#FF9FF3'},
            {'nombre': 'Hogar', 'icono': 'fa-home', 'color': '#54A0FF'},
            {'nombre': 'Otros Gastos', 'icono': 'fa-shopping-cart', 'color': '#A29BFE'},
        ]
        
        categorias_ingresos = [
            {'nombre': 'Salario', 'icono': 'fa-money-check', 'color': '#00D2D3'},
            {'nombre': 'Freelance', 'icono': 'fa-laptop', 'color': '#55A3FF'},
            {'nombre': 'Inversiones', 'icono': 'fa-chart-line', 'color': '#5F27CD'},
            {'nombre': 'Ventas', 'icono': 'fa-cash-register', 'color': '#00D2D3'},
            {'nombre': 'Otros Ingresos', 'icono': 'fa-coins', 'color': '#341F97'},
        ]
        
        # Crear categorías de gastos
        for cat in categorias_gastos:
            Categoria.objects.get_or_create(
                nombre=cat['nombre'],
                tipo='GASTO',
                defaults={
                    'icono': cat['icono'],
                    'color': cat['color'],
                    'es_predeterminada': True
                }
            )
        
        # Crear categorías de ingresos
        for cat in categorias_ingresos:
            Categoria.objects.get_or_create(
                nombre=cat['nombre'],
                tipo='INGRESO',
                defaults={
                    'icono': cat['icono'],
                    'color': cat['color'],
                    'es_predeterminada': True
                }
            )
        
        self.stdout.write(self.style.SUCCESS('Categorías creadas exitosamente'))