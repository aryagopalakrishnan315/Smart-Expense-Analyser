"""
Comprehensive tests for the Expense app — covers expense_list, add_expense,
edit_expense, and delete_expense.
"""

from datetime import date
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Expense


class ExpenseTestBase(TestCase):
    """Shared setup: one authenticated user + one sample expense."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser', password='testpass123'
        )
        self.other = User.objects.create_user(
            username='otheruser', password='testpass123'
        )
        self.expense = Expense.objects.create(
            user=self.user,
            amount='500.00',
            category='food',
            date=date(2024, 6, 15),
            description='Lunch',
        )
        self.client.login(username='testuser', password='testpass123')


# ─── expense_list ────────────────────────────────────────────────────────────

class ExpenseListViewTests(ExpenseTestBase):

    def test_list_renders_for_authenticated_user(self):
        resp = self.client.get(reverse('expense:expense_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Lunch')

    def test_list_redirects_anonymous_user(self):
        self.client.logout()
        resp = self.client.get(reverse('expense:expense_list'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login', resp['Location'])

    def test_list_search_filter(self):
        Expense.objects.create(
            user=self.user, amount='200', category='travel',
            date=date(2024, 6, 20), description='Taxi ride'
        )
        resp = self.client.get(reverse('expense:expense_list'), {'q': 'Taxi'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Taxi')
        self.assertNotContains(resp, 'Lunch')

    def test_list_category_filter(self):
        Expense.objects.create(
            user=self.user, amount='300', category='shopping',
            date=date(2024, 6, 22), description='Clothes'
        )
        resp = self.client.get(
            reverse('expense:expense_list'), {'category': 'shopping'}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Clothes')
        self.assertNotContains(resp, 'Lunch')

    def test_list_isolates_other_users_expenses(self):
        Expense.objects.create(
            user=self.other, amount='999', category='other',
            date=date(2024, 6, 10), description='Secret'
        )
        resp = self.client.get(reverse('expense:expense_list'))
        self.assertNotContains(resp, 'Secret')


# ─── add_expense ─────────────────────────────────────────────────────────────

class AddExpenseViewTests(ExpenseTestBase):

    def test_get_add_expense_page(self):
        resp = self.client.get(reverse('expense:add_expense'))
        self.assertEqual(resp.status_code, 200)

    def test_post_valid_expense(self):
        count_before = Expense.objects.filter(user=self.user).count()
        resp = self.client.post(reverse('expense:add_expense'), {
            'amount': '1500',
            'category': 'bills',
            'date': '2024-07-01',
            'description': 'Electricity bill',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(
            Expense.objects.filter(user=self.user).count(), count_before + 1
        )

    def test_post_invalid_missing_amount(self):
        count_before = Expense.objects.filter(user=self.user).count()
        resp = self.client.post(reverse('expense:add_expense'), {
            'category': 'bills',
            'date': '2024-07-01',
        })
        # Should not create a new expense
        self.assertEqual(
            Expense.objects.filter(user=self.user).count(), count_before
        )

    def test_anonymous_redirect(self):
        self.client.logout()
        resp = self.client.get(reverse('expense:add_expense'))
        self.assertEqual(resp.status_code, 302)


# ─── edit_expense ─────────────────────────────────────────────────────────────

class EditExpenseViewTests(ExpenseTestBase):

    def test_get_edit_expense_page(self):
        resp = self.client.get(
            reverse('expense:edit_expense', args=[self.expense.pk])
        )
        self.assertEqual(resp.status_code, 200)

    def test_post_valid_edit(self):
        resp = self.client.post(
            reverse('expense:edit_expense', args=[self.expense.pk]),
            {
                'amount': '750',
                'category': 'food',
                'date': '2024-06-15',
                'description': 'Updated Lunch',
            }
        )
        self.assertEqual(resp.status_code, 302)
        self.expense.refresh_from_db()
        self.assertEqual(str(self.expense.amount), '750.00')
        self.assertEqual(self.expense.description, 'Updated Lunch')

    def test_other_user_cannot_edit(self):
        self.client.logout()
        self.client.login(username='otheruser', password='testpass123')
        resp = self.client.post(
            reverse('expense:edit_expense', args=[self.expense.pk]),
            {'amount': '1', 'category': 'food', 'date': '2024-06-15'}
        )
        # Should 404 (get_object_or_404 filters by user)
        self.assertEqual(resp.status_code, 404)


# ─── delete_expense ───────────────────────────────────────────────────────────

class DeleteExpenseViewTests(ExpenseTestBase):

    def test_get_delete_confirm_page(self):
        resp = self.client.get(
            reverse('expense:delete_expense', args=[self.expense.pk])
        )
        self.assertEqual(resp.status_code, 200)

    def test_post_deletes_expense(self):
        resp = self.client.post(
            reverse('expense:delete_expense', args=[self.expense.pk])
        )
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Expense.objects.filter(pk=self.expense.pk).exists())

    def test_other_user_cannot_delete(self):
        self.client.logout()
        self.client.login(username='otheruser', password='testpass123')
        resp = self.client.post(
            reverse('expense:delete_expense', args=[self.expense.pk])
        )
        self.assertEqual(resp.status_code, 404)
        self.assertTrue(Expense.objects.filter(pk=self.expense.pk).exists())

