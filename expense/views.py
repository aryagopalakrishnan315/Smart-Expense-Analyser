from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.utils import timezone
from .models import Expense
from notifications.utils import check_and_send_budget_notification, check_large_expense_alert
from income.models import Income


@login_required(login_url='login')
def expense_list(request):
    """
    Displays a comprehensive, paginated list of expenses with
    keyword search, category filter, and date range filtering.
    """
    queryset = Expense.objects.filter(user=request.user).order_by('-date', '-id')

    # Keyword search
    query = request.GET.get('q', '').strip()
    if query:
        queryset = queryset.filter(
            Q(description__icontains=query) | Q(category__icontains=query)
        )

    # Category filter
    selected_category = request.GET.get('category', '').strip()
    if selected_category:
        queryset = queryset.filter(category=selected_category)

    # Date range filters
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    if start_date:
        queryset = queryset.filter(date__gte=start_date)
    if end_date:
        queryset = queryset.filter(date__lte=end_date)

    # Month filter shortcut (e.g. current month)
    month_filter = request.GET.get('month', '').strip()
    if month_filter == 'current':
        today = timezone.localdate()
        queryset = queryset.filter(date__year=today.year, date__month=today.month)

    # Aggregates on filtered results
    total_filtered_amount = queryset.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_count = queryset.count()

    # Pagination: 12 per page
    paginator = Paginator(queryset, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Expense.CATEGORY_CHOICES

    context = {
        'page_obj': page_obj,
        'total_filtered_amount': total_filtered_amount,
        'total_count': total_count,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'start_date': start_date,
        'end_date': end_date,
        'month_filter': month_filter,
    }
    return render(request, 'expense/expense_list.html', context)


@login_required(login_url='login')
def add_expense(request):
    """
    Adds a new expense transaction manually or pre-filled from query parameters.
    """
    if request.method == 'POST':
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        date = request.POST.get('date')
        description = request.POST.get('description', '')

        if not amount or not category or not date:
            messages.error(request, 'Please provide amount, category, and date.')
            initial = {
                'amount': amount or '',
                'category': category or '',
                'date': date or timezone.localdate().strftime('%Y-%m-%d'),
                'description': description,
            }
            return render(request, 'expense/add_expense.html', {'initial': initial, 'categories': Expense.CATEGORY_CHOICES})

        expense = Expense.objects.create(
            user=request.user,
            amount=amount,
            category=category,
            date=date,
            description=description
        )

        # Evaluate alerts
        check_large_expense_alert(request.user, expense)
        check_and_send_budget_notification(request.user)

        messages.success(request, 'Expense recorded successfully.')
        return redirect('expense:expense_list')

    # Pre-fill support for easy hand-off from parser
    initial = {
        'amount': request.GET.get('amount', ''),
        'category': request.GET.get('category', ''),
        'date': request.GET.get('date', timezone.localdate().strftime('%Y-%m-%d')),
        'description': request.GET.get('description', ''),
    }

    return render(request, 'expense/add_expense.html', {'initial': initial, 'categories': Expense.CATEGORY_CHOICES})


@login_required(login_url='login')
def edit_expense(request, pk):
    """
    Edits an existing expense record.
    """
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        date = request.POST.get('date')
        description = request.POST.get('description', '')

        if not amount or not category or not date:
            messages.error(request, 'Please provide amount, category, and date.')
            return render(request, 'expense/edit_expense.html', {
                'expense': expense,
                'categories': Expense.CATEGORY_CHOICES
            })

        expense.amount = amount
        expense.category = category
        expense.date = date
        expense.description = description
        expense.save()

        # Re-evaluate budget alerts
        check_and_send_budget_notification(request.user)
        messages.success(request, 'Expense updated successfully.')
        return redirect('expense:expense_list')

    return render(request, 'expense/edit_expense.html', {
        'expense': expense,
        'categories': Expense.CATEGORY_CHOICES
    })


@login_required(login_url='login')
def delete_expense(request, pk):
    """
    Deletes an existing expense record.
    """
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        expense.delete()
        # Re-evaluate budget notifications
        check_and_send_budget_notification(request.user)
        messages.success(request, 'Expense deleted successfully.')
        return redirect('expense:expense_list')

    return render(request, 'expense/delete_confirm.html', {'expense': expense})