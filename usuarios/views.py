from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum
import json

from .forms import RegistroForm, PerfilForm
from .models import PerfilUsuario
from transacciones.models import Transaccion  # Import necesario para contar ingresos/gastos

# Registro de usuario
def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Crear perfil automáticamente
            PerfilUsuario.objects.create(usuario=user)
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, f'¡Bienvenido {username}!')
            return redirect('dashboard')
    else:
        form = RegistroForm()
    return render(request, 'usuarios/registro.html', {'form': form})

# Vista de perfil con conteo de ingresos y gastos
@login_required
def perfil(request):
    perfil = PerfilUsuario.objects.get(usuario=request.user)
    form = PerfilForm(instance=perfil)

    if request.method == 'POST':
        form = PerfilForm(request.POST, request.FILES, instance=perfil)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('perfil')

    # Conteo de ingresos y gastos del usuario
    ingresos_count = Transaccion.objects.filter(usuario=request.user, tipo='INGRESO').count()
    gastos_count = Transaccion.objects.filter(usuario=request.user, tipo='GASTO').count()

    return render(request, 'usuarios/perfil.html', {
        'form': form,
        'ingresos_count': ingresos_count,
        'gastos_count': gastos_count,
    })

# Reporte anual de transacciones por mes
@login_required
def reporte_anual(request):
    año = request.GET.get('año', timezone.now().year)

    try:
        año = int(año)
    except:
        año = timezone.now().year

    meses = []
    ingresos_mensuales = []
    gastos_mensuales = []
    balances_mensuales = []

    nombres_meses = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun',
                    'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

    for mes in range(1, 13):
        transacciones_mes = Transaccion.objects.filter(
            usuario=request.user,
            fecha__year=año,
            fecha__month=mes
        )

        ingresos = transacciones_mes.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
        gastos = transacciones_mes.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0

        meses.append(nombres_meses[mes - 1])
        ingresos_mensuales.append(float(ingresos))
        gastos_mensuales.append(float(gastos))
        balances_mensuales.append(float(ingresos - gastos))

    transacciones_año = Transaccion.objects.filter(usuario=request.user, fecha__year=año)

    total_ingresos = transacciones_año.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    total_gastos = transacciones_año.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0

    top_gastos = transacciones_año.filter(tipo='GASTO').values('categoria__nombre').annotate(
        total=Sum('monto')).order_by('-total')[:5]

    context = {
        'año': año,
        'total_ingresos': total_ingresos,
        'total_gastos': total_gastos,
        'balance_anual': total_ingresos - total_gastos,
        'meses': json.dumps(meses),
        'ingresos_mensuales': json.dumps(ingresos_mensuales),
        'gastos_mensuales': json.dumps(gastos_mensuales),
        'balances_mensuales': json.dumps(balances_mensuales),
        'top_gastos': top_gastos,
    }

    return render(request, 'reportes/reporte_anual.html', context)

# ✅ Función para cerrar sesión
def cerrar_sesion(request):
    logout(request)
    return redirect('login')
