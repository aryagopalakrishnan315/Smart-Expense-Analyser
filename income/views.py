from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.utils import timezone
from .models import Income, RecurringIncome


@login_required(login_url='login')
def income_list(request):
    """
    Displays all income transactions with keyword search, date filtering,
    recurring income summary, and pagination.
    """
    queryset = Income.objects.filter(user=request.user).order_by('-date', '-id')

    # Keyword search
    query = request.GET.get('q', '').strip()
    if query:
        queryset = queryset.filter(
            Q(source__icontains=query) | Q(description__icontains=query)
        )

    # Date filters
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    if start_date:
        queryset = queryset.filter(date__gte=start_date)
    if end_date:
        queryset = queryset.filter(date__lte=end_date)

    month_filter = request.GET.get('month', '').strip()
    if month_filter == 'current':
        today = timezone.localdate()
        queryset = queryset.filter(date__year=today.year, date__month=today.month)

    total_filtered_amount = queryset.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_count = queryset.count()

    # Active recurring income count & total
    active_recurring = RecurringIncome.objects.filter(user=request.user, is_active=True)
    recurring_monthly_sum = active_recurring.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')

    # Pagination: 12 items per page
    paginator = Paginator(queryset, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'total_filtered_amount': total_filtered_amount,
        'total_count': total_count,
        'query': query,
        'start_date': start_date,
        'end_date': end_date,
        'month_filter': month_filter,
        'recurring_count': active_recurring.count(),
        'recurring_monthly_sum': recurring_monthly_sum,
    }
    return render(request, 'income/income_list.html', context)


@login_required(login_url='login')
def add_income(request):
    """
    Records an income transaction manually, with optional recurring trigger.
    """
    if request.method == 'POST':
        amount = request.POST.get('amount')
        source = request.POST.get('source')
        date = request.POST.get('date')
        description = request.POST.get('description', '')
        is_recurring = request.POST.get('is_recurring') == 'on'

        if not amount or not source or not date:
            messages.error(request, 'Please provide amount, source, and date.')
            today_str = timezone.localdate().strftime('%Y-%m-%d')
            return render(request, 'income/add_income.html', {'today_str': today_str})

        Income.objects.create(
            user=request.user,
            amount=amount,
            source=source,
            date=date,
            description=description,
            is_recurring=is_recurring
        )

        # If user checked 'also set up as recurring income stream'
        if is_recurring:
            RecurringIncome.objects.get_or_create(
                user=request.user,
                source=source,
                defaults={
                    'amount': amount,
                    'frequency': 'monthly',
                    'credit_day': 1,
                    'description': description or f"Auto-created from income: {source}"
                }
            )

        messages.success(request, 'Income logged successfully.')
        return redirect('income:income_list')

    today_str = timezone.localdate().strftime('%Y-%m-%d')
    return render(request, 'income/add_income.html', {'today_str': today_str})


@login_required(login_url='login')
def edit_income(request, pk):
    """
    Edits an existing income entry.
    """
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        income.amount = request.POST.get('amount')
        income.source = request.POST.get('source')
        income.date = request.POST.get('date')
        income.description = request.POST.get('description', '')
        income.is_recurring = request.POST.get('is_recurring') == 'on'
        income.save()

        messages.success(request, 'Income updated successfully.')
        return redirect('income:income_list')

    return render(request, 'income/edit_income.html', {'income': income})


@login_required(login_url='login')
def delete_income(request, pk):
    """
    Deletes an existing income entry.
    """
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        income.delete()
        messages.success(request, 'Income deleted successfully.')
        return redirect('income:income_list')

    return render(request, 'income/delete_confirm.html', {'income': income})


@login_required(login_url='login')
def recurring_income_list(request):
    """
    Management dashboard for regular recurring income streams (salaries, dividends, retainers).
    Provides automatic processing into regular income records.
    """
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create':
            source = request.POST.get('source', '').strip()
            amount = request.POST.get('amount')
            frequency = request.POST.get('frequency', 'monthly')
            credit_day = int(request.POST.get('credit_day', 1))
            description = request.POST.get('description', '')

            if source and amount:
                RecurringIncome.objects.create(
                    user=request.user,
                    source=source,
                    amount=amount,
                    frequency=frequency,
                    credit_day=max(1, min(31, credit_day)),
                    description=description,
                    is_active=True
                )
                messages.success(request, f'Recurring income stream "{source}" created.')
            return redirect('income:recurring_list')

        elif action == 'toggle':
            pk = request.POST.get('pk') or request.POST.get('stream_id')
            rec = get_object_or_404(RecurringIncome, pk=pk, user=request.user)
            rec.is_active = not rec.is_active
            rec.save()
            messages.success(request, f'Status for "{rec.source}" updated.')
            return redirect('income:recurring_list')

        elif action == 'delete':
            pk = request.POST.get('pk') or request.POST.get('stream_id')
            rec = get_object_or_404(RecurringIncome, pk=pk, user=request.user)
            rec.delete()
            messages.success(request, f'Recurring income stream deleted.')
            return redirect('income:recurring_list')

        elif action == 'process_due':
            # Auto-credits active recurring streams into Income table for current month
            today = timezone.localdate()
            active_items = RecurringIncome.objects.filter(user=request.user, is_active=True)
            credited_count = 0

            for item in active_items:
                # Check if already credited this month
                exists = Income.objects.filter(
                    user=request.user,
                    source=item.source,
                    date__year=today.year,
                    date__month=today.month,
                    is_recurring=True
                ).exists()

                if not exists:
                    # Choose date based on credit_day or today
                    try:
                        credit_date = today.replace(day=min(item.credit_day, 28))
                    except ValueError:
                        credit_date = today

                    Income.objects.create(
                        user=request.user,
                        amount=item.amount,
                        source=item.source,
                        date=credit_date,
                        description=f"Auto-credited recurring income ({item.frequency.capitalize()})",
                        is_recurring=True
                    )
                    credited_count += 1

            if credited_count > 0:
                messages.success(request, f"Successfully processed {credited_count} recurring income payment(s) for this month.")
            else:
                messages.info(request, "All active recurring incomes have already been credited for this month.")

            return redirect('income:recurring_list')

    recurring_streams = RecurringIncome.objects.filter(user=request.user).order_by('-is_active', 'source')
    total_active_sum = recurring_streams.filter(is_active=True).aggregate(t=Sum('amount'))['t'] or Decimal('0.00')

    context = {
        'recurring_streams': recurring_streams,
        'total_active_sum': total_active_sum,
        'frequencies': RecurringIncome.FREQUENCY_CHOICES,
    }
    return render(request, 'income/recurring_income_list.html', context)
