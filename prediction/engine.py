import calendar
from datetime import date, timedelta
from decimal import Decimal
from django.db.models import Sum
from income.models import Income
from expense.models import Expense
from budget.models import Budget


def get_month_range(year, month):
    """Returns the first date of the month and first date of the next month."""
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)
    return start_date, end_date


def get_historical_monthly_expenses(user, target_date, num_months=3):
    """
    Fetches monthly expense totals and category breakdowns for the past N months
    excluding the current month.
    """
    history = []
    curr_year = target_date.year
    curr_month = target_date.month

    for i in range(1, num_months + 1):
        m = curr_month - i
        y = curr_year
        while m <= 0:
            m += 12
            y -= 1

        start_date, end_date = get_month_range(y, m)
        _, days_in_month = calendar.monthrange(y, m)

        qs = Expense.objects.filter(user=user, date__gte=start_date, date__lt=end_date)
        total = qs.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')

        cat_breakdown = {}
        for row in qs.values('category').annotate(t=Sum('amount')):
            cat_breakdown[row['category']] = float(row['t'])

        history.append({
            'year': y,
            'month': m,
            'month_name': start_date.strftime('%B %Y'),
            'total': float(total),
            'days': days_in_month,
            'daily_avg': float(total) / days_in_month if days_in_month > 0 else 0,
            'categories': cat_breakdown
        })

    return history


def calculate_eom_prediction(user, today):
    """
    Predicts End-of-Month (EOM) total expense using blended daily burn rate
    (Current Velocity + Historical Baseline).
    """
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    days_elapsed = today.day
    days_remaining = days_in_month - days_elapsed

    start_date, next_month_date = get_month_range(today.year, today.month)

    # Current month expenses so far
    current_qs = Expense.objects.filter(user=user, date__gte=start_date, date__lt=next_month_date)
    spent_so_far = float(current_qs.aggregate(t=Sum('amount'))['t'] or 0.0)

    # Category breakdown so far
    current_cat_breakdown = {}
    for row in current_qs.values('category').annotate(t=Sum('amount')):
        current_cat_breakdown[row['category']] = float(row['t'])

    # Current daily rate
    current_daily_rate = spent_so_far / days_elapsed if days_elapsed > 0 else 0.0

    # Historical daily rate from past 3 months
    history = get_historical_monthly_expenses(user, today, num_months=3)
    valid_history = [h for h in history if h['total'] > 0]

    if valid_history:
        # Weighted historical daily rate (more recent months have higher weight)
        weights = [0.5, 0.3, 0.2][:len(valid_history)]
        weight_sum = sum(weights)
        norm_weights = [w / weight_sum for w in weights]
        hist_daily_rate = sum(h['daily_avg'] * w for h, w in zip(valid_history, norm_weights))

        # Dynamic Bayesian blending weight based on month progress
        # Day 1 -> 90% historical, 10% current; Day 30 -> 10% historical, 90% current
        progress_ratio = days_elapsed / days_in_month
        blended_daily_rate = (progress_ratio * current_daily_rate) + ((1 - progress_ratio) * hist_daily_rate)
    else:
        blended_daily_rate = current_daily_rate

    # Projected spend for the rest of the month
    projected_remaining_spend = blended_daily_rate * days_remaining
    projected_eom_total = round(spent_so_far + projected_remaining_spend, 2)

    # Current Budget
    budget_obj = Budget.objects.filter(
        user=user,
        month__year=today.year,
        month__month=today.month
    ).first()
    monthly_budget = float(budget_obj.amount) if budget_obj else 0.0

    # Run-out date prediction
    exhaustion_date_str = None
    days_to_exhaustion = None
    if monthly_budget > 0 and blended_daily_rate > 0:
        remaining_budget = monthly_budget - spent_so_far
        if remaining_budget > 0:
            days_to_exhaustion = int(remaining_budget / blended_daily_rate)
            if days_to_exhaustion < days_remaining:
                exhaust_date = today + timedelta(days=days_to_exhaustion)
                exhaustion_date_str = exhaust_date.strftime('%d %B %Y')
        else:
            # Already exceeded
            days_to_exhaustion = 0
            exhaustion_date_str = "Already Exceeded"

    # Risk level calculation
    if monthly_budget > 0:
        projected_ratio = (projected_eom_total / monthly_budget) * 100
        if projected_ratio >= 115:
            risk_level = "Critical"
            risk_color = "#ef4444"
        elif projected_ratio >= 100:
            risk_level = "High"
            risk_color = "#f97316"
        elif projected_ratio >= 85:
            risk_level = "Moderate"
            risk_color = "#f59e0b"
        else:
            risk_level = "Low"
            risk_color = "#10b981"
    else:
        risk_level = "No Budget Set"
        risk_color = "#64748b"
        projected_ratio = 0

    return {
        'spent_so_far': round(spent_so_far, 2),
        'days_elapsed': days_elapsed,
        'days_remaining': days_remaining,
        'days_in_month': days_in_month,
        'current_daily_rate': round(current_daily_rate, 2),
        'blended_daily_rate': round(blended_daily_rate, 2),
        'projected_eom_total': projected_eom_total,
        'monthly_budget': monthly_budget,
        'budget_variance': round(monthly_budget - projected_eom_total, 2) if monthly_budget > 0 else 0,
        'exhaustion_date': exhaustion_date_str,
        'days_to_exhaustion': days_to_exhaustion,
        'risk_level': risk_level,
        'risk_color': risk_color,
        'projected_ratio': round(projected_ratio, 1),
        'current_cat_breakdown': current_cat_breakdown
    }


def calculate_next_month_prediction(user, today, eom_stats):
    """
    Predicts next month's total and category-wise expenditure using
    Exponentially Weighted Moving Average (EWMA) across historical and current month.
    """
    # Categories list
    all_categories = ['food', 'travel', 'shopping', 'bills', 'education', 'health', 'other']

    # Historical months
    history = get_historical_monthly_expenses(user, today, num_months=3)

    # Current month projected category totals
    # Scale current month categories to full month projection
    spent_so_far = eom_stats['spent_so_far']
    projected_eom_total = eom_stats['projected_eom_total']
    current_cat_projected = {}

    for cat in all_categories:
        cat_spent = eom_stats['current_cat_breakdown'].get(cat, 0.0)
        if spent_so_far > 0:
            share = cat_spent / spent_so_far
            current_cat_projected[cat] = round(share * projected_eom_total, 2)
        else:
            current_cat_projected[cat] = 0.0

    # Build sequence of past months + current projected month
    # Sequence ordered from oldest to newest
    month_data_series = []
    for h in reversed(history):
        if h['total'] > 0:
            month_data_series.append(h['categories'])

    if projected_eom_total > 0:
        month_data_series.append(current_cat_projected)

    predicted_categories = {}
    total_predicted_expense = 0.0

    for cat in all_categories:
        values = [m.get(cat, 0.0) for m in month_data_series]
        if not values or sum(values) == 0:
            predicted_categories[cat] = 0.0
            continue

        # Exponentially Weighted Average (recent values weighted higher)
        n = len(values)
        if n == 1:
            pred_val = values[0]
        elif n == 2:
            pred_val = (values[0] * 0.35) + (values[1] * 0.65)
        elif n == 3:
            pred_val = (values[0] * 0.20) + (values[1] * 0.30) + (values[2] * 0.50)
        else:
            weights = [0.10, 0.20, 0.30, 0.40][-n:]
            w_sum = sum(weights)
            pred_val = sum(v * (w / w_sum) for v, w in zip(values, weights))

        pred_val = round(pred_val, 2)
        predicted_categories[cat] = pred_val
        total_predicted_expense += pred_val

    total_predicted_expense = round(total_predicted_expense, 2)

    # Next month calendar info
    if today.month == 12:
        next_m_num = 1
        next_y_num = today.year + 1
    else:
        next_m_num = today.month + 1
        next_y_num = today.year

    next_month_name = date(next_y_num, next_m_num, 1).strftime('%B %Y')

    return {
        'next_month_name': next_month_name,
        'next_year': next_y_num,
        'next_month': next_m_num,
        'total_predicted_expense': total_predicted_expense,
        'predicted_categories': predicted_categories
    }


def calculate_budget_recommendation(user, today, next_month_pred):
    """
    Intelligently recommends next month's overall budget based on:
    - Predicted expenses
    - Average monthly income (50/30/20 financial rule)
    - Prudent 5-10% contingency safety buffer
    """
    # Calculate user's average monthly income over last 3 months
    income_qs = Income.objects.filter(user=user)
    recent_incomes = income_qs.order_by('-date')[:20]
    total_income_val = sum(float(i.amount) for i in recent_incomes)
    avg_income = (total_income_val / 3.0) if total_income_val > 0 else 0.0

    predicted_expense = next_month_pred['total_predicted_expense']

    # Recommended budget calculation
    if predicted_expense > 0:
        # Standard recommendation: predicted expenses + 7% contingency buffer
        rec_budget = round(predicted_expense * 1.07, -2) # Round to nearest 100

        # If user has income data, ensure it respects healthy savings rate
        if avg_income > 0:
            max_safe_budget = round(avg_income * 0.85, -2) # Leave at least 15% for savings
            if rec_budget > max_safe_budget:
                rec_budget = max_safe_budget
                budget_note = "Calibrated to protect a minimum 15% savings rate from your estimated income."
            else:
                savings_projected = avg_income - rec_budget
                savings_pct = round((savings_projected / avg_income) * 100, 1)
                budget_note = f"Enables an estimated savings of ₹{savings_projected:,.0f} ({savings_pct}%) next month."
        else:
            budget_note = "Includes a 7% safety cushion over your predicted expenses."
    else:
        # Fallback if no history
        rec_budget = 15000.0
        budget_note = "Baseline default recommendation until spending patterns are logged."

    # Category-wise recommended allocation
    category_budget_recommendations = {}
    for cat, val in next_month_pred['predicted_categories'].items():
        category_budget_recommendations[cat] = round(val * 1.05, 2)

    return {
        'recommended_budget': float(rec_budget),
        'budget_note': budget_note,
        'avg_income': round(avg_income, 2),
        'category_budgets': category_budget_recommendations
    }


def generate_smart_financial_insights(eom_stats, next_pred, budget_rec, today):
    """
    Generates actionable, rule-based AI financial insights.
    """
    insights = []
    days_left = eom_stats['days_remaining']
    spent = eom_stats['spent_so_far']
    budget = eom_stats['monthly_budget']
    burn_rate = eom_stats['blended_daily_rate']
    projected = eom_stats['projected_eom_total']

    # 1. Budget Pace & Daily Cap Insight
    if budget > 0:
        rem_budget = budget - spent
        if rem_budget > 0 and days_left > 0:
            safe_daily_cap = rem_budget / days_left
            if safe_daily_cap < burn_rate:
                insights.append({
                    'type': 'warning',
                    'icon': '⚠️',
                    'title': 'Daily Spending Cap Required',
                    'text': f"To stay within your ₹{budget:,.0f} budget, limit your daily spending to ₹{safe_daily_cap:,.0f}/day for the remaining {days_left} days (currently burning ₹{burn_rate:,.0f}/day)."
                })
            else:
                surplus = rem_budget - (burn_rate * days_left)
                insights.append({
                    'type': 'success',
                    'icon': '✅',
                    'title': 'On Track for Surplus',
                    'text': f"Great pacing! At your current spending rate, you are on track to end the month with a surplus of ~₹{surplus:,.0f}."
                })
        elif rem_budget <= 0:
            insights.append({
                'type': 'danger',
                'icon': '🚨',
                'title': 'Monthly Budget Exceeded',
                'text': f"You have exceeded your monthly budget by ₹{abs(rem_budget):,.0f}. Every additional rupee spent will increase your monthly deficit."
            })

    # 2. Run-out Date Warning
    if eom_stats.get('exhaustion_date') and eom_stats['exhaustion_date'] != "Already Exceeded":
        insights.append({
            'type': 'warning',
            'icon': '📅',
            'title': 'Predicted Budget Exhaustion',
            'text': f"At current velocity, your allocated budget will be completely exhausted on {eom_stats['exhaustion_date']}."
        })

    # 3. Dominant Category Insight
    cat_breakdown = eom_stats.get('current_cat_breakdown', {})
    if cat_breakdown and spent > 0:
        top_cat = max(cat_breakdown.items(), key=lambda x: x[1])
        top_cat_pct = round((top_cat[1] / spent) * 100, 1)
        if top_cat_pct >= 35:
            insights.append({
                'type': 'info',
                'icon': '💡',
                'title': f"Heavy Concentration in {top_cat[0].title()}",
                'text': f"'{top_cat[0].title()}' accounts for {top_cat_pct}% (₹{top_cat[1]:,.0f}) of all your spending this month. Trimming this category offers the fastest path to savings."
            })

    # 4. Next Month Outlook
    next_pred_val = next_pred['total_predicted_expense']
    if next_pred_val > 0:
        insights.append({
            'type': 'info',
            'icon': '🔮',
            'title': f"Forecast for {next_pred['next_month_name']}",
            'text': f"Our statistical model forecasts total expenses of ₹{next_pred_val:,.0f} next month. We recommend establishing a budget of ₹{budget_rec['recommended_budget']:,.0f}."
        })

    return insights
