import json
from decimal import Decimal
from django.shortcuts import render
from django.db.models import Sum
from django.utils import timezone
from django.contrib.auth.decorators import login_required

from income.models import Income
from expense.models import Expense
from budget.models import Budget
from notifications.models import Notification


@login_required(login_url='login')
def dashboard(request):

    today = timezone.localdate()

    # First day of current month
    month_start = today.replace(day=1)

    # First day of next month
    if today.month == 12:
        next_month = today.replace(
            year=today.year + 1,
            month=1,
            day=1
        )
    else:
        next_month = today.replace(
            month=today.month + 1,
            day=1
        )

    # Current month's income
    income_qs = Income.objects.filter(
        user=request.user,
        date__gte=month_start,
        date__lt=next_month
    )
    total_income = income_qs.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Current month's expense
    expense_qs = Expense.objects.filter(
        user=request.user,
        date__gte=month_start,
        date__lt=next_month
    )
    total_expense = expense_qs.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    # Remaining balance
    remaining_balance = total_income - total_expense

    # Current month's category-wise expenses
    category_expenses = expense_qs.values(
        'category'
    ).annotate(
        total=Sum('amount')
    ).order_by('-total')

    # Current month's budget
    budget = Budget.objects.filter(
        user=request.user,
        month__year=today.year,
        month__month=today.month
    ).first()

    monthly_budget = budget.amount if budget else Decimal('0.00')

    # Remaining budget
    remaining_budget = monthly_budget - total_expense

    # Budget alert & calculation
    if monthly_budget > 0:
        budget_percentage = round(float((total_expense / monthly_budget) * 100), 1)
    else:
        budget_percentage = 0.0

    if budget_percentage >= 100:
        budget_alert = "Your monthly budget has been exceeded."
        budget_status = "danger"
    elif budget_percentage >= 80:
        budget_alert = (
            "Warning: You have used 80% or more "
            "of your monthly budget."
        )
        budget_status = "warning"
    else:
        budget_alert = ""
        budget_status = "normal"

    # Category breakdown for charts & list
    category_breakdown = []
    cat_labels = []
    cat_values = []
    for item in category_expenses:
        cat_name = item['category'].capitalize()
        cat_val = float(item['total'])
        pct = round((cat_val / float(total_expense) * 100), 1) if total_expense > 0 else 0
        cat_labels.append(cat_name)
        cat_values.append(cat_val)
        category_breakdown.append({
            'category': cat_name,
            'total': item['total'],
            'percentage': pct
        })
            # ---------- Smart Expense Analysis ----------
    highest_category = None
    highest_amount = Decimal('0.00')

    if category_expenses:
        highest_category = category_expenses[0]['category'].capitalize()
        highest_amount = category_expenses[0]['total']

    smart_insights = []

    if highest_category:
        smart_insights.append(
            f"{highest_category} is your highest spending category this month (₹{highest_amount})."
        )

    if budget_percentage >= 100:
        smart_insights.append("You have exceeded your monthly budget.")
    elif budget_percentage >= 80:
        smart_insights.append("You have used more than 80% of your monthly budget.")

    if remaining_budget > 0:
        smart_insights.append(
            f"You still have ₹{remaining_budget} remaining in your budget."
        )
    else:
        smart_insights.append("No budget remaining for this month.")

    # Daily spending trend for the current month
    daily_expenses = expense_qs.values('date').annotate(
        total=Sum('amount')
    ).order_by('date')

    daily_trend_labels = [
        item['date'].strftime('%d %b')
        for item in daily_expenses
    ]
    daily_trend_values = [
        float(item['total'])
        for item in daily_expenses
    ]

    # Past 6 Months Income vs Expense trend
    six_months_labels = []
    six_months_income = []
    six_months_expense = []

    for i in range(5, -1, -1):
        m_offset = today.month - i
        y_offset = today.year

        while m_offset <= 0:
            m_offset += 12
            y_offset -= 1

        m_start = today.replace(year=y_offset, month=m_offset, day=1)

        if m_offset == 12:
            m_end = m_start.replace(year=y_offset + 1, month=1, day=1)
        else:
            m_end = m_start.replace(month=m_offset + 1, day=1)

        m_inc = Income.objects.filter(
            user=request.user,
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(t=Sum('amount'))['t'] or Decimal('0.00')

        m_exp = Expense.objects.filter(
            user=request.user,
            date__gte=m_start,
            date__lt=m_end
        ).aggregate(t=Sum('amount'))['t'] or Decimal('0.00')

        six_months_labels.append(m_start.strftime('%b %Y'))
        six_months_income.append(float(m_inc))
        six_months_expense.append(float(m_exp))

    # Recent transactions
    recent_expenses = Expense.objects.filter(
        user=request.user
    ).order_by('-date', '-id')[:5]

    recent_incomes = Income.objects.filter(
        user=request.user
    ).order_by('-date', '-id')[:5]

    user_profile = getattr(request.user, 'profile', None)

    user_category = user_profile.get_category_display() if user_profile else "Member"

    # User notifications
    user_notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:8]
    unread_notifications_count = Notification.objects.filter(user=request.user, is_read=False).count()

    return render(
        request,
        'dashboard/dashboard.html',
        {
            'total_income': total_income,
            'total_expense': total_expense,
            'remaining_balance': remaining_balance,
            'category_expenses': category_breakdown,
            'monthly_budget': monthly_budget,
            'remaining_budget': remaining_budget,
            'budget_percentage': min(budget_percentage, 100),
            'budget_percentage_raw': budget_percentage,
            'budget_alert': budget_alert,
            'budget_status': budget_status,
            'current_month_name': today.strftime('%B %Y'),
            'user_category': user_category,
            'recent_expenses': recent_expenses,
            'recent_incomes': recent_incomes,
            'notifications': user_notifications,
            'unread_notifications_count': unread_notifications_count,
            # Chart data (JSON strings for script insertion)
            'cat_labels_json': json.dumps(cat_labels),
            'cat_values_json': json.dumps(cat_values),
            'daily_trend_labels_json': json.dumps(daily_trend_labels),
            'daily_trend_values_json': json.dumps(daily_trend_values),
            'six_months_labels_json': json.dumps(six_months_labels),
            'six_months_income_json': json.dumps(six_months_income),
            'six_months_expense_json': json.dumps(six_months_expense),
            'income_num': float(total_income),
            'expense_num': float(total_expense),
            'budget_num': float(monthly_budget),
            'smart_insights': smart_insights,
        }
    )