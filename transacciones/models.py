from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal

class Categoria(models.Model):
    TIPO_CHOICES = [
        ('INGRESO', 'Ingreso'),
        ('GASTO', 'Gasto'),
    ]
    
    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    icono = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default='#000000')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    es_predeterminada = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"
    
    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['tipo', 'nombre']

class Transaccion(models.Model):
    TIPO_CHOICES = [
        ('INGRESO', 'Ingreso'),
        ('GASTO', 'Gasto'),
    ]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transacciones')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True)
    monto = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    descripcion = models.TextField(blank=True)
    fecha = models.DateField()
    hora = models.TimeField(auto_now_add=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.monto} - {self.fecha}"
    
    class Meta:
        verbose_name = "Transacción"
        verbose_name_plural = "Transacciones"
        ordering = ['-fecha', '-hora']

class Balance(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='balances')
    fecha = models.DateField()
    total_ingresos = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_gastos = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    def calcular_balance(self):
        self.balance = self.total_ingresos - self.total_gastos
        self.save()
    
    def __str__(self):
        return f"Balance de {self.usuario.username} - {self.fecha}"
    
    class Meta:
        verbose_name = "Balance"
        verbose_name_plural = "Balances"
        unique_together = ['usuario', 'fecha']
        ordering = ['-fecha']