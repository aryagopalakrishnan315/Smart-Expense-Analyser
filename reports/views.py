from decimal import Decimal
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from reportlab.pdfgen import canvas

from income.models import Income
from expense.models import Expense
from budget.models import Budget
from openpyxl import Workbook


@login_required(login_url='login')
def financial_report(request):

    # Get selected month and year
    month = int(request.GET.get('month', 0))
    year = int(request.GET.get('year', 0))

    # If no month/year is selected, use current month
    from django.utils import timezone
    today = timezone.localdate()

    if month == 0:
        month = today.month

    if year == 0:
        year = today.year

    # Income for selected month
    income_qs = Income.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    total_income = income_qs.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Expense for selected month
    expense_qs = Expense.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    total_expense = expense_qs.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Monthly budget
    budget = Budget.objects.filter(
        user=request.user,
        month__year=year,
        month__month=month
    ).first()

    monthly_budget = budget.amount if budget else Decimal('0.00')

    # Calculations
    remaining_balance = total_income - total_expense
    remaining_budget = monthly_budget - total_expense

    # Category-wise expenses
    category_expenses = expense_qs.values(
        'category'
    ).annotate(
        total=Sum('amount')
    ).order_by('-total')

    # Report data
    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'monthly_budget': monthly_budget,
        'remaining_balance': remaining_balance,
        'remaining_budget': remaining_budget,
        'category_expenses': category_expenses,
        'selected_month': month,
        'selected_year': year,
        'income_records': income_qs.order_by('-date'),
        'expense_records': expense_qs.order_by('-date'),
    }

    return render(
        request,
        'reports/financial_report.html',
        context
    )


@login_required(login_url='login')
def financial_report_pdf(request):

    from django.utils import timezone

    today = timezone.localdate()

    # Get selected month and year
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    # Income for selected month
    income_qs = Income.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    total_income = income_qs.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Expenses for selected month
    expense_qs = Expense.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    total_expense = expense_qs.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Monthly budget
    budget = Budget.objects.filter(
        user=request.user,
        month__year=year,
        month__month=month
    ).first()

    monthly_budget = budget.amount if budget else Decimal('0.00')

    # Calculations
    remaining_balance = total_income - total_expense
    remaining_budget = monthly_budget - total_expense

    # Create PDF response
    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="financial_report_{month}_{year}.pdf"'
    )

    # Create PDF
    pdf = canvas.Canvas(response)

    # Title
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(
        180,
        800,
        "Financial Report"
    )

    # Report period
    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50,
        775,
        f"Report Period: {month}/{year}"
    )

    # Financial summary
    y = 730

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(
        50,
        y,
        "Financial Summary"
    )

    y -= 30

    pdf.setFont("Helvetica", 11)

    pdf.drawString(
        60,
        y,
        f"Total Income: Rs. {total_income}"
    )

    y -= 25

    pdf.drawString(
        60,
        y,
        f"Total Expense: Rs. {total_expense}"
    )

    y -= 25

    pdf.drawString(
        60,
        y,
        f"Remaining Balance: Rs. {remaining_balance}"
    )

    y -= 25

    pdf.drawString(
        60,
        y,
        f"Monthly Budget: Rs. {monthly_budget}"
    )

    y -= 25

    pdf.drawString(
        60,
        y,
        f"Remaining Budget: Rs. {remaining_budget}"
    )

    # Expense details
    y -= 45

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(
        50,
        y,
        "Expense Details"
    )

    y -= 25

    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawString(50, y, "Date")
    pdf.drawString(130, y, "Category")
    pdf.drawString(250, y, "Description")
    pdf.drawString(450, y, "Amount")

    y -= 20

    pdf.setFont("Helvetica", 9)

    for expense in expense_qs.order_by('-date'):

        pdf.drawString(
            50,
            y,
            str(expense.date)
        )

        pdf.drawString(
            130,
            y,
            expense.get_category_display()
        )

        description = expense.description or "-"

        pdf.drawString(
            250,
            y,
            description[:30]
        )

        pdf.drawString(
            450,
            y,
            f"Rs. {expense.amount}"
        )

        y -= 20

        # New page when required
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 9)
            y = 800

    pdf.save()

    return response
@login_required(login_url='login')
def financial_report_excel(request):

    from django.utils import timezone

    today = timezone.localdate()

    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))

    income_qs = Income.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    expense_qs = Expense.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    total_income = income_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_expense = expense_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    budget = Budget.objects.filter(
        user=request.user,
        month__year=year,
        month__month=month
    ).first()

    monthly_budget = budget.amount if budget else Decimal('0.00')

    remaining_balance = total_income - total_expense
    remaining_budget = monthly_budget - total_expense

    wb = Workbook()
    ws = wb.active
    ws.title = "Financial Report"

    # Heading
    ws.append(["Smart Expense Analyzer - Financial Report"])
    ws.append([f"Month: {month}/{year}"])
    ws.append([])

    # Summary
    ws.append(["Financial Summary"])
    ws.append(["Total Income", float(total_income)])
    ws.append(["Total Expense", float(total_expense)])
    ws.append(["Monthly Budget", float(monthly_budget)])
    ws.append(["Remaining Balance", float(remaining_balance)])
    ws.append(["Remaining Budget", float(remaining_budget)])
    ws.append([])

    # Income
    ws.append(["Income Details"])
    ws.append(["Date", "Source", "Description", "Amount"])

    for income in income_qs.order_by('-date'):
        ws.append([
            str(income.date),
            income.source,
            income.description,
            float(income.amount)
        ])

    ws.append([])
    ws.append(["Expense Details"])
    ws.append(["Date", "Category", "Description", "Amount"])

    for expense in expense_qs.order_by('-date'):
        ws.append([
            str(expense.date),
            expense.get_category_display(),
            expense.description,
            float(expense.amount)
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="financial_report_{month}_{year}.xlsx"'
    )

    wb.save(response)

    return response