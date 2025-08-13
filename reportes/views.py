from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
from transacciones.models import Transaccion, Categoria
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import json

@login_required
def exportar_excel(request):
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')

    wb = openpyxl.Workbook()
    ws_transacciones = wb.active
    ws_transacciones.title = "Transacciones"

    encabezados = ['Fecha', 'Tipo', 'Categoría', 'Monto', 'Descripción']
    for col, encabezado in enumerate(encabezados, 1):
        celda = ws_transacciones.cell(row=1, column=col, value=encabezado)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        celda.alignment = Alignment(horizontal="center")

    transacciones = Transaccion.objects.filter(usuario=request.user)
    if fecha_inicio:
        transacciones = transacciones.filter(fecha__gte=fecha_inicio)
    if fecha_fin:
        transacciones = transacciones.filter(fecha__lte=fecha_fin)

    for row, transaccion in enumerate(transacciones, 2):
        ws_transacciones.cell(row=row, column=1, value=transaccion.fecha.strftime('%d/%m/%Y'))
        ws_transacciones.cell(row=row, column=2, value=transaccion.get_tipo_display())
        ws_transacciones.cell(row=row, column=3, value=transaccion.categoria.nombre if transaccion.categoria else '')
        ws_transacciones.cell(row=row, column=4, value=float(transaccion.monto))
        ws_transacciones.cell(row=row, column=5, value=transaccion.descripcion)
        color = "008000" if transaccion.tipo == 'INGRESO' else "FF0000"
        ws_transacciones.cell(row=row, column=4).font = Font(color=color)

    for column in ws_transacciones.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        ws_transacciones.column_dimensions[column_letter].width = (max_length + 2) * 1.2

    ws_resumen = wb.create_sheet("Resumen")

    total_ingresos = transacciones.filter(tipo='INGRESO').aggregate(Sum('monto'))['monto__sum'] or 0
    total_gastos = transacciones.filter(tipo='GASTO').aggregate(Sum('monto'))['monto__sum'] or 0
    balance = total_ingresos - total_gastos

    resumen_data = [
        ['Concepto', 'Monto'],
        ['Total Ingresos', float(total_ingresos)],
        ['Total Gastos', float(total_gastos)],
        ['Balance', float(balance)],
    ]

    for row_idx, row_data in enumerate(resumen_data, 1):
        for col_idx, value in enumerate(row_data, 1):
            celda = ws_resumen.cell(row=row_idx, column=col_idx, value=value)
            if row_idx == 1:
                celda.font = Font(bold=True, color="FFFFFF")
                celda.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            elif col_idx == 2:
                if row_idx == 2:
                    celda.font = Font(color="008000")
                elif row_idx == 3:
                    celda.font = Font(color="FF0000")
                elif row_idx == 4:
                    celda.font = Font(color="0000FF", bold=True)

    ws_categorias = wb.create_sheet("Por Categoría")
    gastos_categoria = transacciones.filter(tipo='GASTO').values('categoria__nombre').annotate(
        total=Sum('monto'), cantidad=Count('id')
    ).order_by('-total')

    encabezados_cat = ['Categoría', 'Total', 'Cantidad']
    for col, encabezado in enumerate(encabezados_cat, 1):
        celda = ws_categorias.cell(row=1, column=col, value=encabezado)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")

    for row, categoria in enumerate(gastos_categoria, 2):
        ws_categorias.cell(row=row, column=1, value=categoria['categoria__nombre'])
        ws_categorias.cell(row=row, column=2, value=float(categoria['total']))
        ws_categorias.cell(row=row, column=3, value=categoria['cantidad'])

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=finanzas_{timezone.now().strftime("%Y%m%d")}.xlsx'
    wb.save(response)
    return response

@login_required
def reporte_mensual(request):
    mes = request.GET.get('mes', timezone.now().month)
    año = request.GET.get('año', timezone.now().year)

    try:
        mes = int(mes)
        año = int(año)
    except:
        mes = timezone.now().month
        año = timezone.now().year

    transacciones = Transaccion.objects.filter(
        usuario=request.user,
        fecha__year=año,
        fecha__month=mes
    )

    total_ingresos = transacciones.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    total_gastos = transacciones.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0
    balance = total_ingresos - total_gastos

    num_ingresos = transacciones.filter(tipo='INGRESO').count()
    num_gastos = transacciones.filter(tipo='GASTO').count()

    promedio_ingresos = transacciones.filter(tipo='INGRESO').aggregate(promedio=Avg('monto'))['promedio'] or 0
    promedio_gastos = transacciones.filter(tipo='GASTO').aggregate(promedio=Avg('monto'))['promedio'] or 0

    gastos_por_categoria = transacciones.filter(tipo='GASTO').values(
        'categoria__nombre', 'categoria__color'
    ).annotate(total=Sum('monto'), cantidad=Count('id')).order_by('-total')

    ingresos_por_categoria = transacciones.filter(tipo='INGRESO').values(
        'categoria__nombre', 'categoria__color'
    ).annotate(total=Sum('monto'), cantidad=Count('id')).order_by('-total')

    dias_mes = []
    ingresos_diarios = []
    gastos_diarios = []
    balance_diario = []

    primer_dia = datetime(año, mes, 1).date()
    ultimo_dia = datetime(año + 1, 1, 1).date() - timedelta(days=1) if mes == 12 else datetime(año, mes + 1, 1).date() - timedelta(days=1)

    dia_actual = primer_dia
    while dia_actual <= ultimo_dia:
        dias_mes.append(dia_actual.day)
        ing = transacciones.filter(tipo='INGRESO', fecha=dia_actual).aggregate(total=Sum('monto'))['total'] or 0
        gas = transacciones.filter(tipo='GASTO', fecha=dia_actual).aggregate(total=Sum('monto'))['total'] or 0
        ingresos_diarios.append(float(ing))
        gastos_diarios.append(float(gas))
        balance_diario.append(float(ing - gas))
        dia_actual += timedelta(days=1)

    context = {
        'lista_meses': list(range(1, 13)),
        'mes': mes,
        'año': año,
        'total_ingresos': total_ingresos,
        'total_gastos': total_gastos,
        'balance': balance,
        'num_ingresos': num_ingresos,
        'num_gastos': num_gastos,
        'promedio_ingresos': promedio_ingresos,
        'promedio_gastos': promedio_gastos,
        'gastos_por_categoria': gastos_por_categoria,
        'ingresos_por_categoria': ingresos_por_categoria,
        'dias_mes': json.dumps(dias_mes),
        'ingresos_diarios': json.dumps(ingresos_diarios),
        'gastos_diarios': json.dumps(gastos_diarios),
        'balance_diario': json.dumps(balance_diario),
        'categorias_gastos_labels': json.dumps([item['categoria__nombre'] for item in gastos_por_categoria]),
        'categorias_gastos_data': json.dumps([float(item['total']) for item in gastos_por_categoria]),
        'categorias_gastos_colors': json.dumps([item['categoria__color'] for item in gastos_por_categoria]),
    }

    return render(request, 'reportes/reporte_mensual.html', context)

@login_required
def reporte_anual(request):
    año = request.GET.get('año', timezone.now().year)
    try:
        año = int(año)
    except:
        año = timezone.now().year

    # ✅ Lista de años para el selector en el HTML
    lista_años = list(range(2020, 2026))  # puedes cambiar el rango según necesites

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

    resumen_mensual = zip(meses, ingresos_mensuales, gastos_mensuales, balances_mensuales)

    transacciones_año = Transaccion.objects.filter(usuario=request.user, fecha__year=año)
    total_ingresos = transacciones_año.filter(tipo='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    total_gastos = transacciones_año.filter(tipo='GASTO').aggregate(total=Sum('monto'))['total'] or 0

    top_gastos = transacciones_año.filter(tipo='GASTO').values('categoria__nombre').annotate(
        total=Sum('monto')
    ).order_by('-total')[:5]

    context = {
        'año': año,
        'lista_años': lista_años,  # ✅ Esta línea es la que permite generar el selector sin filtros inválidos
        'total_ingresos': total_ingresos,
        'total_gastos': total_gastos,
        'balance_anual': total_ingresos - total_gastos,
        'meses': json.dumps(meses),
        'ingresos_mensuales': json.dumps(ingresos_mensuales),
        'gastos_mensuales': json.dumps(gastos_mensuales),
        'balances_mensuales': json.dumps(balances_mensuales),
        'top_gastos': top_gastos,
        'resumen_mensual': list(resumen_mensual),  
    }

    return render(request, 'reportes/reporte_anual.html', context)
