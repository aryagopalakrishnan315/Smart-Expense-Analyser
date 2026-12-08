from decimal import Decimal
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db.models import Sum

from expense.models import Expense
from budget.models import Budget
from .models import Notification


def check_and_send_budget_notification(user):
    """
    Evaluates current month's spending against the set budget.
    If the 80% or 100% threshold is reached:
      1. Creates a Notification in the database (for the Dashboard).
      2. Dispatches an email to user.email.
    Uses an anti-spam check to send each milestone only once per calendar month.
    """
    today = timezone.localdate()
    month_start = today.replace(day=1)

    if today.month == 12:
        next_month = today.replace(year=today.year + 1, month=1, day=1)
    else:
        next_month = today.replace(month=today.month + 1, day=1)

    # 1. Fetch current month's budget
    budget_obj = Budget.objects.filter(
        user=user,
        month__year=today.year,
        month__month=today.month
    ).first()

    if not budget_obj or budget_obj.amount <= 0:
        return None  # No active budget to evaluate against

    monthly_budget = float(budget_obj.amount)

    # 2. Aggregate total expenses for current month
    total_expense_dec = Expense.objects.filter(
        user=user,
        date__gte=month_start,
        date__lt=next_month
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    total_expense = float(total_expense_dec)
    percentage = (total_expense / monthly_budget) * 100

    alert_type = None
    title = ""
    message = ""

    # 3. Check thresholds (Exceeded >= 100%, Warning >= 80%)
    if percentage >= 100:
        alert_type = 'budget_exceeded'
        title = f"🚨 Monthly Budget Exceeded ({today.strftime('%B %Y')})"
        message = (
            f"Hello {user.username},\n\n"
            f"Your expenses for {today.strftime('%B %Y')} have reached ₹{total_expense:,.2f}, "
            f"exceeding your monthly budget of ₹{monthly_budget:,.2f} ({percentage:.1f}% used).\n\n"
            f"Current Deficit: ₹{abs(monthly_budget - total_expense):,.2f}\n\n"
            f"Please visit your Smart Expense Analyzer dashboard to review your category breakdown "
            f"and daily spending caps.\n\n"
            f"— Smart Expense Analyzer"
        )
    elif percentage >= 80:
        alert_type = 'budget_warning'
        title = f"⚠️ Budget Alert: 80% Threshold Reached ({today.strftime('%B %Y')})"
        message = (
            f"Hello {user.username},\n\n"
            f"You have utilized {percentage:.1f}% of your monthly budget for {today.strftime('%B %Y')}.\n\n"
            f"• Total Spent: ₹{total_expense:,.2f}\n"
            f"• Monthly Budget: ₹{monthly_budget:,.2f}\n"
            f"• Remaining Budget: ₹{(monthly_budget - total_expense):,.2f}\n\n"
            f"Consider monitoring discretionary expenses for the remainder of the month.\n\n"
            f"— Smart Expense Analyzer"
        )

    if not alert_type:
        return None  # Within safe budget limits (< 80%)

    # 4. Anti-Spam Check: Don't repeat the same milestone alert in the same month
    already_sent = Notification.objects.filter(
        user=user,
        notification_type=alert_type,
        created_at__date__gte=month_start
    ).exists()

    if already_sent:
        return None  # Already notified for this milestone

    # 5. Create in-app Notification (displayed on the dashboard)
    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=alert_type
    )

    # 6. Send email to registered email
    if user.email:
        try:
            send_mail(
                subject=title,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True
            )
        except Exception as e:
            print(f"[SmartExpense Notification] Failed to send email to {user.email}: {e}")

    return notification


def check_large_expense_alert(user, expense):
    """
    Evaluates an individual expense. If it exceeds 40% of the active monthly budget
    or is >= ₹10,000, logs a 'high_expense' alert and sends an email.
    """
    today = timezone.localdate()
    budget_obj = Budget.objects.filter(
        user=user,
        month__year=today.year,
        month__month=today.month
    ).first()

    exp_amount = float(expense.amount)
    is_large = False
    reason = ""

    if budget_obj and budget_obj.amount > 0:
        budget_amt = float(budget_obj.amount)
        if exp_amount >= (0.40 * budget_amt):
            is_large = True
            pct = (exp_amount / budget_amt) * 100
            reason = f"This single transaction accounts for {pct:.1f}% of your monthly budget (₹{budget_amt:,.2f})."
    else:
        if exp_amount >= 10000:
            is_large = True
            reason = "This transaction is unusually large (₹10,000 or greater)."

    if not is_large:
        return None

    cat_name = expense.get_category_display() if hasattr(expense, 'get_category_display') else expense.category
    title = f"💸 Large Expense Alert: ₹{exp_amount:,.2f} ({cat_name})"
    message = (
        f"Hello {user.username},\n\n"
        f"A high expense of ₹{exp_amount:,.2f} was recorded under '{cat_name}' on {expense.date}.\n"
        f"{reason}\n\n"
        f"Description: {expense.description or 'No description provided'}\n\n"
        f"Please verify this transaction on your Smart Expense Analyzer dashboard.\n\n"
        f"— Smart Expense Analyzer"
    )

    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type='high_expense'
    )

    if user.email:
        try:
            send_mail(
                subject=title,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True
            )
        except Exception as e:
            print(f"[SmartExpense Notification] Failed to send email to {user.email}: {e}")

    return notification
