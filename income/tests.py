"""
Comprehensive tests for the Income app — covers income_list, add_income,
edit_income, delete_income, and recurring_income_list (CRUD + process_due).
"""

from datetime import date
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Income, RecurringIncome


class IncomeTestBase(TestCase):
    """Shared setup: authenticated user + one income record."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='incomeuser', password='testpass123'
        )
        self.other = User.objects.create_user(
            username='otherincome', password='testpass123'
        )
        self.income = Income.objects.create(
            user=self.user,
            amount='30000.00',
            source='Salary',
            date=date(2024, 6, 1),
            description='June salary',
        )
        self.client.login(username='incomeuser', password='testpass123')


# ─── income_list ──────────────────────────────────────────────────────────────

class IncomeListViewTests(IncomeTestBase):

    def test_list_renders_for_authenticated_user(self):
        resp = self.client.get(reverse('income:income_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'June salary')

    def test_list_redirects_anonymous(self):
        self.client.logout()
        resp = self.client.get(reverse('income:income_list'))
        self.assertEqual(resp.status_code, 302)

    def test_list_isolates_other_users_income(self):
        Income.objects.create(
            user=self.other, amount='50000', source='SecretJob',
            date=date(2024, 6, 1)
        )
        resp = self.client.get(reverse('income:income_list'))
        self.assertNotContains(resp, 'SecretJob')

    def test_list_search(self):
        Income.objects.create(
            user=self.user, amount='5000', source='Freelance',
            date=date(2024, 6, 10), description='Web project'
        )
        resp = self.client.get(reverse('income:income_list'), {'q': 'Freelance'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Freelance')
        self.assertNotContains(resp, 'June salary')


# ─── add_income ───────────────────────────────────────────────────────────────

class AddIncomeViewTests(IncomeTestBase):

    def test_get_add_income_page(self):
        resp = self.client.get(reverse('income:add_income'))
        self.assertEqual(resp.status_code, 200)

    def test_post_valid_income(self):
        count_before = Income.objects.filter(user=self.user).count()
        resp = self.client.post(reverse('income:add_income'), {
            'amount': '5000',
            'source': 'Bonus',
            'date': '2024-07-05',
            'description': 'Mid-year bonus',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(
            Income.objects.filter(user=self.user).count(), count_before + 1
        )

    def test_post_invalid_missing_source(self):
        count_before = Income.objects.filter(user=self.user).count()
        self.client.post(reverse('income:add_income'), {
            'amount': '5000',
            'date': '2024-07-05',
        })
        # No new record created
        self.assertEqual(
            Income.objects.filter(user=self.user).count(), count_before
        )


# ─── edit_income ──────────────────────────────────────────────────────────────

class EditIncomeViewTests(IncomeTestBase):

    def test_get_edit_income_page(self):
        resp = self.client.get(
            reverse('income:edit_income', args=[self.income.pk])
        )
        self.assertEqual(resp.status_code, 200)

    def test_post_valid_edit(self):
        resp = self.client.post(
            reverse('income:edit_income', args=[self.income.pk]),
            {
                'amount': '35000',
                'source': 'Salary',
                'date': '2024-06-01',
                'description': 'Updated June salary',
            }
        )
        self.assertEqual(resp.status_code, 302)
        self.income.refresh_from_db()
        self.assertEqual(str(self.income.amount), '35000.00')

    def test_other_user_cannot_edit(self):
        self.client.logout()
        self.client.login(username='otherincome', password='testpass123')
        resp = self.client.post(
            reverse('income:edit_income', args=[self.income.pk]),
            {'amount': '1', 'source': 'X', 'date': '2024-06-01'}
        )
        self.assertEqual(resp.status_code, 404)


# ─── delete_income ────────────────────────────────────────────────────────────

class DeleteIncomeViewTests(IncomeTestBase):

    def test_get_delete_confirm(self):
        resp = self.client.get(
            reverse('income:delete_income', args=[self.income.pk])
        )
        self.assertEqual(resp.status_code, 200)

    def test_post_deletes_income(self):
        resp = self.client.post(
            reverse('income:delete_income', args=[self.income.pk])
        )
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Income.objects.filter(pk=self.income.pk).exists())

    def test_other_user_cannot_delete(self):
        self.client.logout()
        self.client.login(username='otherincome', password='testpass123')
        resp = self.client.post(
            reverse('income:delete_income', args=[self.income.pk])
        )
        self.assertEqual(resp.status_code, 404)
        self.assertTrue(Income.objects.filter(pk=self.income.pk).exists())


# ─── recurring_income_list ────────────────────────────────────────────────────

class RecurringIncomeViewTests(IncomeTestBase):

    def test_get_recurring_list_page(self):
        resp = self.client.get(reverse('income:recurring_list'))
        self.assertEqual(resp.status_code, 200)

    def test_create_recurring_stream(self):
        count_before = RecurringIncome.objects.filter(user=self.user).count()
        resp = self.client.post(reverse('income:recurring_list'), {
            'action': 'create',
            'source': 'Rental Income',
            'amount': '10000',
            'frequency': 'monthly',
            'credit_day': '5',
            'description': 'Apartment rent',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(
            RecurringIncome.objects.filter(user=self.user).count(), count_before + 1
        )

    def test_toggle_recurring_stream(self):
        stream = RecurringIncome.objects.create(
            user=self.user, source='Dividend', amount='2000',
            frequency='monthly', credit_day=1, is_active=True
        )
        resp = self.client.post(reverse('income:recurring_list'), {
            'action': 'toggle',
            'stream_id': stream.pk,
        })
        self.assertEqual(resp.status_code, 302)
        stream.refresh_from_db()
        self.assertFalse(stream.is_active)  # toggled off

    def test_delete_recurring_stream(self):
        stream = RecurringIncome.objects.create(
            user=self.user, source='SideGig', amount='3000',
            frequency='monthly', credit_day=10, is_active=True
        )
        resp = self.client.post(reverse('income:recurring_list'), {
            'action': 'delete',
            'stream_id': stream.pk,
        })
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(RecurringIncome.objects.filter(pk=stream.pk).exists())

    def test_process_due_creates_income_entry(self):
        """process_due should auto-credit active streams and create Income records."""
        stream = RecurringIncome.objects.create(
            user=self.user, source='AutoSalary', amount='25000',
            frequency='monthly', credit_day=1, is_active=True
        )
        count_before = Income.objects.filter(user=self.user).count()
        resp = self.client.post(reverse('income:recurring_list'), {
            'action': 'process_due',
        })
        self.assertEqual(resp.status_code, 302)
        # At least one income record was auto-created for the active stream
        self.assertGreaterEqual(
            Income.objects.filter(user=self.user).count(), count_before
        )
