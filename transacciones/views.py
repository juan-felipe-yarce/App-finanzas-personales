from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Transaccion, Categoria, Balance
from .forms import TransaccionForm
import json

@login_required
def dashboard(request):
    hoy = timezone.now().date()
    inicio_semana = hoy - timedelta(days=hoy.weekday())
    inicio_mes = hoy.replace(day=1)

    transacciones_hoy = Transaccion.objects.filter(usuario=request.user, fecha=hoy)
    ingresos_hoy = transacciones_hoy.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    gastos_hoy = transacciones_hoy.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0

    transacciones_semana = Transaccion.objects.filter(
        usuario=request.user, fecha__gte=inicio_semana, fecha__lte=hoy
    )
    ingresos_semana = transacciones_semana.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    gastos_semana = transacciones_semana.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0

    transacciones_mes = Transaccion.objects.filter(
        usuario=request.user, fecha__gte=inicio_mes, fecha__lte=hoy
    )
    ingresos_mes = transacciones_mes.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    gastos_mes = transacciones_mes.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0

    ultimas_transacciones = Transaccion.objects.filter(usuario=request.user).select_related('categoria')[:10]

    gastos_por_categoria = transacciones_mes.filter(tipo='GASTO') \
        .values('categoria__nombre').annotate(total=Sum('monto')).order_by('-total')

    categorias_labels = [item['categoria__nombre'] for item in gastos_por_categoria]
    categorias_data = [float(item['total']) for item in gastos_por_categoria]

    balances_semana = []
    fechas_semana = []
    for i in range(7):
        fecha = hoy - timedelta(days=6 - i)
        ingresos = Transaccion.objects.filter(usuario=request.user, tipo='INGRESO', fecha=fecha)\
            .aggregate(total=Sum('monto'))['total'] or 0
        gastos = Transaccion.objects.filter(usuario=request.user, tipo='GASTO', fecha=fecha)\
            .aggregate(total=Sum('monto'))['total'] or 0
        balances_semana.append(float(ingresos - gastos))
        fechas_semana.append(fecha.strftime('%d/%m'))

    context = {
        'ingresos_hoy': ingresos_hoy,
        'gastos_hoy': gastos_hoy,
        'balance_hoy': ingresos_hoy - gastos_hoy,
        'ingresos_semana': ingresos_semana,
        'gastos_semana': gastos_semana,
        'balance_semana': ingresos_semana - gastos_semana,
        'ingresos_mes': ingresos_mes,
        'gastos_mes': gastos_mes,
        'balance_mes': ingresos_mes - gastos_mes,
        'ultimas_transacciones': ultimas_transacciones,
        'categorias_labels': json.dumps(categorias_labels),
        'categorias_data': json.dumps(categorias_data),
        'balances_semana': json.dumps(balances_semana),
        'fechas_semana': json.dumps(fechas_semana),
    }

    return render(request, 'transacciones/dashboard.html', context)
@login_required
def nueva_transaccion(request):
    if request.method == 'POST':
        form = TransaccionForm(request.POST, user=request.user)
        if form.is_valid():
            transaccion = form.save(commit=False)
            transaccion.usuario = request.user
            transaccion.save()

            # Actualizar o crear balance del día
            balance, created = Balance.objects.get_or_create(
                usuario=request.user,
                fecha=transaccion.fecha
            )

            ingresos = Transaccion.objects.filter(
                usuario=request.user,
                fecha=transaccion.fecha,
                tipo='INGRESO'
            ).aggregate(total=Sum('monto'))['total'] or 0

            gastos = Transaccion.objects.filter(
                usuario=request.user,
                fecha=transaccion.fecha,
                tipo='GASTO'
            ).aggregate(total=Sum('monto'))['total'] or 0

            balance.total_ingresos = ingresos
            balance.total_gastos = gastos
            balance.calcular_balance()

            messages.success(request, 'Transacción registrada correctamente')
            return redirect('dashboard')
    else:
        form = TransaccionForm(user=request.user)

    # 🔧 Agregado para que las categorías lleguen al HTML
    categorias = Categoria.objects.filter(
        Q(usuario=request.user) | Q(es_predeterminada=True)
    )

    return render(request, 'transacciones/nueva_transaccion.html', {
        'form': form,
        'categorias': categorias  # ✅ clave para JS en el template
    })
@login_required
def lista_transacciones(request):
    transacciones = Transaccion.objects.filter(usuario=request.user)

    # Filtros
    tipo = request.GET.get('tipo')
    categoria = request.GET.get('categoria')
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')

    if tipo:
        transacciones = transacciones.filter(tipo=tipo)
    if categoria:
        transacciones = transacciones.filter(categoria_id=categoria)
    if fecha_inicio:
        transacciones = transacciones.filter(fecha__gte=fecha_inicio)
    if fecha_fin:
        transacciones = transacciones.filter(fecha__lte=fecha_fin)

    categorias = Categoria.objects.filter(
        Q(usuario=request.user) | Q(es_predeterminada=True)
    )

    context = {
        'transacciones': transacciones,
        'categorias': categorias,
    }

    return render(request, 'transacciones/lista_transacciones.html', context)


@login_required
def editar_transaccion(request, pk):
    transaccion = get_object_or_404(Transaccion, pk=pk, usuario=request.user)

    if request.method == 'POST':
        form = TransaccionForm(request.POST, instance=transaccion, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transacción actualizada correctamente')
            return redirect('lista_transacciones')
    else:
        form = TransaccionForm(instance=transaccion, user=request.user)

    return render(request, 'transacciones/editar_transaccion.html', {
        'form': form,
        'transaccion': transaccion
    })


@login_required
def eliminar_transaccion(request, pk):
    transaccion = get_object_or_404(Transaccion, pk=pk, usuario=request.user)

    if request.method == 'POST':
        fecha = transaccion.fecha
        transaccion.delete()

        balance = Balance.objects.filter(usuario=request.user, fecha=fecha).first()
        if balance:
            ingresos = Transaccion.objects.filter(
                usuario=request.user,
                fecha=fecha,
                tipo='INGRESO'
            ).aggregate(total=Sum('monto'))['total'] or 0

            gastos = Transaccion.objects.filter(
                usuario=request.user,
                fecha=fecha,
                tipo='GASTO'
            ).aggregate(total=Sum('monto'))['total'] or 0

            balance.total_ingresos = ingresos
            balance.total_gastos = gastos
            balance.calcular_balance()

        messages.success(request, 'Transacción eliminada correctamente')
        return redirect('lista_transacciones')

    return render(request, 'transacciones/eliminar_transaccion.html', {
        'transaccion': transaccion
    })
