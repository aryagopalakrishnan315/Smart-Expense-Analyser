from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Budget
from notifications.utils import check_and_send_budget_notification


@login_required(login_url='login')
def set_budget(request):
    """
    Sets or updates a user's monthly budget limit, shows historical budgets,
    and triggers instant notification recalculation.
    """
    today = timezone.localdate()

    if request.method == 'POST':
        action = request.POST.get('action', 'save')

        if action == 'save':
            amount = request.POST.get('amount')
            month_str = request.POST.get('month')

            if not amount:
                messages.error(request, 'Please provide a valid budget amount.')
                return redirect('budget:set_budget')

            try:
                parsed_date = datetime.strptime(month_str, '%Y-%m-%d').date()
            except (ValueError, TypeError):
                try:
                    parsed_date = datetime.strptime(month_str, '%Y-%m').date().replace(day=1)
                except Exception:
                    parsed_date = today.replace(day=1)

            # Standardize date to 1st of month
            parsed_date = parsed_date.replace(day=1)

            existing_budget = Budget.objects.filter(
                user=request.user,
                month__year=parsed_date.year,
                month__month=parsed_date.month
            ).first()

            if existing_budget:
                existing_budget.amount = amount
                existing_budget.month = parsed_date
                existing_budget.save()
            else:
                Budget.objects.create(
                    user=request.user,
                    amount=amount,
                    month=parsed_date
                )

            # Re-evaluate budget alerts in case current spending already exceeds or approaches new budget
            check_and_send_budget_notification(request.user)

            messages.success(request, f'Monthly budget for {parsed_date.strftime("%B %Y")} set successfully.')
            return redirect('budget:set_budget')

    # Current month's budget
    current_budget = Budget.objects.filter(
        user=request.user,
        month__year=today.year,
        month__month=today.month
    ).first()

    # Budget history (latest first)
    budget_history = Budget.objects.filter(user=request.user).order_by('-month')

    context = {
        'current_budget': current_budget,
        'budget_history': budget_history,
        'today_month_str': today.strftime('%Y-%m'),
        'current_month_name': today.strftime('%B %Y'),
    }
    return render(request, 'budget/set_budget.html', context)


@login_required(login_url='login')
def delete_budget(request, pk):
    """
    Deletes an existing monthly budget record.
    """
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        budget.delete()
        messages.success(request, 'Budget removed successfully.')
        return redirect('budget:set_budget')
    return redirect('budget:set_budget')