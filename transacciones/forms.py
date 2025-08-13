from django import forms
from .models import Transaccion, Categoria
from django.db.models import Q

class TransaccionForm(forms.ModelForm):
    class Meta:
        model = Transaccion
        fields = ['tipo', 'categoria', 'monto', 'descripcion', 'fecha']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'monto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            # Mostrar solo categorías del usuario o predeterminadas
            self.fields['categoria'].queryset = Categoria.objects.filter(
                Q(usuario=user) | Q(es_predeterminada=True)
            )