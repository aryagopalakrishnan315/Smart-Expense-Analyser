import json
from datetime import date
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from budget.models import Budget
from .engine import (
    calculate_eom_prediction,
    calculate_next_month_prediction,
    calculate_budget_recommendation,
    generate_smart_financial_insights
)


@login_required(login_url='login')
def prediction_dashboard(request):
    today = timezone.localdate()

    # 1. End-of-Month (EOM) Prediction
    eom_stats = calculate_eom_prediction(request.user, today)

    # 2. Next Month Category & Total Prediction
    next_pred = calculate_next_month_prediction(request.user, today, eom_stats)

    # 3. Recommended Budget
    budget_rec = calculate_budget_recommendation(request.user, today, next_pred)

    # 4. Actionable AI Insights
    insights = generate_smart_financial_insights(eom_stats, next_pred, budget_rec, today)

    # Format Category Predictions for Chart.js
    cat_names = []
    cat_values = []
    for cat, val in next_pred['predicted_categories'].items():
        if val > 0:
            cat_names.append(cat.capitalize())
            cat_values.append(val)

    context = {
        'today': today,
        'current_month_name': today.strftime('%B %Y'),
        'eom': eom_stats,
        'next_pred': next_pred,
        'budget_rec': budget_rec,
        'insights': insights,
        # Chart JSON data
        'cat_names_json': json.dumps(cat_names),
        'cat_values_json': json.dumps(cat_values),
        'eom_spent': eom_stats['spent_so_far'],
        'eom_projected': eom_stats['projected_eom_total'],
        'current_budget': eom_stats['monthly_budget'],
        'rec_budget': budget_rec['recommended_budget'],
    }

    return render(request, 'prediction/prediction.html', context)


@login_required(login_url='login')
def apply_recommended_budget(request):
    """
    Applies the system-recommended budget for the next calendar month.
    """
    if request.method == 'POST':
        today = timezone.localdate()
        eom_stats = calculate_eom_prediction(request.user, today)
        next_pred = calculate_next_month_prediction(request.user, today, eom_stats)
        budget_rec = calculate_budget_recommendation(request.user, today, next_pred)

        target_year = next_pred['next_year']
        target_month = next_pred['next_month']
        rec_amount = budget_rec['recommended_budget']
        target_date = date(target_year, target_month, 1)

        # Update or create the budget for the next month
        existing_budget = Budget.objects.filter(
            user=request.user,
            month__year=target_year,
            month__month=target_month
        ).first()

        if existing_budget:
            existing_budget.amount = rec_amount
            existing_budget.month = target_date
            existing_budget.save()
        else:
            Budget.objects.create(
                user=request.user,
                amount=rec_amount,
                month=target_date
            )

        messages.success(
            request,
            f"Successfully applied recommended budget of ₹{rec_amount:,.0f} for {next_pred['next_month_name']}!"
        )

    return redirect('prediction:dashboard')
