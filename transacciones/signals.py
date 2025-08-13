from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Transaccion, Balance
from django.db.models import Sum

@receiver([post_save, post_delete], sender=Transaccion)
def actualizar_balance(sender, instance, **kwargs):
    """Actualiza automáticamente el balance cuando se crea, edita o elimina una transacción"""
    balance, created = Balance.objects.get_or_create(
        usuario=instance.usuario,
        fecha=instance.fecha
    )
    
    # Recalcular totales
    ingresos = Transaccion.objects.filter(
        usuario=instance.usuario,
        fecha=instance.fecha,
        tipo='INGRESO'
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    gastos = Transaccion.objects.filter(
        usuario=instance.usuario,
        fecha=instance.fecha,
        tipo='GASTO'
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    balance.total_ingresos = ingresos
    balance.total_gastos = gastos
    balance.calcular_balance()