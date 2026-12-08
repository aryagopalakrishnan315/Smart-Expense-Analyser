from decimal import Decimal
from datetime import date
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core import mail

from budget.models import Budget
from expense.models import Expense
from notifications.models import Notification
from notifications.utils import check_and_send_budget_notification, check_large_expense_alert


class NotificationEngineTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='password123'
        )
        self.client = Client()
        self.client.login(username='testuser', password='password123')
        self.today = date.today()

        # Set up a budget of 10,000 for this month
        self.budget = Budget.objects.create(
            user=self.user,
            amount=Decimal('10000.00'),
            month=self.today.replace(day=1)
        )

    def test_no_notification_under_threshold(self):
        # 5,000 spent out of 10,000 (50%) -> No alert
        Expense.objects.create(
            user=self.user,
            amount=Decimal('5000.00'),
            category='food',
            date=self.today
        )
        notif = check_and_send_budget_notification(self.user)
        self.assertIsNone(notif)
        self.assertEqual(Notification.objects.filter(user=self.user).count(), 0)

    def test_warning_notification_at_80_percent(self):
        # 8,500 spent out of 10,000 (85%) -> Warning alert
        Expense.objects.create(
            user=self.user,
            amount=Decimal('8500.00'),
            category='shopping',
            date=self.today
        )
        notif = check_and_send_budget_notification(self.user)
        self.assertIsNotNone(notif)
        self.assertEqual(notif.notification_type, 'budget_warning')
        self.assertIn('80%', notif.title)
        self.assertFalse(notif.is_read)
        # Check email sent
        self.assertTrue(len(mail.outbox) >= 1)
        self.assertEqual(mail.outbox[0].to, ['testuser@example.com'])

    def test_exceeded_notification_at_100_percent(self):
        # 10,500 spent out of 10,000 (105%) -> Exceeded alert
        Expense.objects.create(
            user=self.user,
            amount=Decimal('10500.00'),
            category='travel',
            date=self.today
        )
        notif = check_and_send_budget_notification(self.user)
        self.assertIsNotNone(notif)
        self.assertEqual(notif.notification_type, 'budget_exceeded')
        self.assertIn('Exceeded', notif.title)

    def test_anti_spam_prevents_duplicate_notifications(self):
        # First trigger at 85%
        Expense.objects.create(
            user=self.user,
            amount=Decimal('8500.00'),
            category='bills',
            date=self.today
        )
        notif1 = check_and_send_budget_notification(self.user)
        self.assertIsNotNone(notif1)

        # Subsequent expense in the same month at 88%
        Expense.objects.create(
            user=self.user,
            amount=Decimal('300.00'),
            category='food',
            date=self.today
        )
        notif2 = check_and_send_budget_notification(self.user)
        self.assertIsNone(notif2)
        # Still only 1 warning notification
        self.assertEqual(
            Notification.objects.filter(user=self.user, notification_type='budget_warning').count(),
            1
        )

    def test_large_expense_alert(self):
        # Expense of 4,500 out of 10,000 budget is 45% (>= 40% threshold)
        exp = Expense.objects.create(
            user=self.user,
            amount=Decimal('4500.00'),
            category='shopping',
            date=self.today,
            description='Bought winter jacket'
        )
        notif = check_large_expense_alert(self.user, exp)
        self.assertIsNotNone(notif)
        self.assertEqual(notif.notification_type, 'high_expense')
        self.assertIn('Large Expense Alert', notif.title)
        self.assertIn('winter jacket', notif.message)

    def test_mark_as_read_view(self):
        notif = Notification.objects.create(
            user=self.user,
            title='Test Alert',
            message='Test message',
            notification_type='info'
        )
        url = reverse('notifications:mark_read', kwargs={'pk': notif.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)

    def test_mark_all_as_read_view(self):
        Notification.objects.create(user=self.user, title='Alert 1', message='M1', notification_type='info')
        Notification.objects.create(user=self.user, title='Alert 2', message='M2', notification_type='info')
        self.assertEqual(Notification.objects.filter(user=self.user, is_read=False).count(), 2)

        url = reverse('notifications:mark_all_read')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Notification.objects.filter(user=self.user, is_read=False).count(), 0)

    def test_delete_notification_view(self):
        notif = Notification.objects.create(
            user=self.user,
            title='Delete Me',
            message='To be deleted',
            notification_type='info'
        )
        url = reverse('notifications:delete', kwargs={'pk': notif.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Notification.objects.filter(id=notif.id).exists())

    def test_notification_list_view(self):
        Notification.objects.create(user=self.user, title='N1', message='M1', notification_type='info', is_read=False)
        Notification.objects.create(user=self.user, title='N2', message='M2', notification_type='info', is_read=True)

        url = reverse('notifications:list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Notification Center')
        self.assertContains(response, 'N1')
        self.assertContains(response, 'N2')

        # Filter unread
        response_unread = self.client.get(url + '?status=unread')
        self.assertEqual(response_unread.status_code, 200)
        self.assertContains(response_unread, 'N1')
        self.assertNotContains(response_unread, 'N2')
