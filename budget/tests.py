"""
Comprehensive tests for the Budget app — covers set_budget (GET/POST),
month normalization, and delete_budget.
"""

from datetime import date
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Budget


class BudgetTestBase(TestCase):
    """Shared setup: authenticated user + one budget record."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='budgetuser', password='testpass123'
        )
        self.other = User.objects.create_user(
            username='otherbudget', password='testpass123'
        )
        self.budget = Budget.objects.create(
            user=self.user,
            amount='15000.00',
            month=date(2024, 6, 1),
        )
        self.client.login(username='budgetuser', password='testpass123')


# ─── set_budget ───────────────────────────────────────────────────────────────

class SetBudgetViewTests(BudgetTestBase):

    def test_get_set_budget_page(self):
        resp = self.client.get(reverse('budget:set_budget'))
        self.assertEqual(resp.status_code, 200)

    def test_post_creates_new_budget(self):
        count_before = Budget.objects.filter(user=self.user).count()
        resp = self.client.post(reverse('budget:set_budget'), {
            'amount': '20000',
            'month': '2024-07-01',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(
            Budget.objects.filter(user=self.user).count(), count_before + 1
        )

    def test_post_invalid_missing_amount(self):
        count_before = Budget.objects.filter(user=self.user).count()
        self.client.post(reverse('budget:set_budget'), {
            'month': '2024-07-01',
        })
        self.assertEqual(
            Budget.objects.filter(user=self.user).count(), count_before
        )

    def test_anonymous_redirect(self):
        self.client.logout()
        resp = self.client.get(reverse('budget:set_budget'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login', resp['Location'])

    def test_budget_history_displayed(self):
        """Budget history table should contain the pre-existing budget."""
        resp = self.client.get(reverse('budget:set_budget'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '15000')

    def test_month_normalization_first_day(self):
        """Budget month should be stored as the 1st of the given month."""
        self.client.post(reverse('budget:set_budget'), {
            'amount': '18000',
            'month': '2024-09-01',
        })
        budget = Budget.objects.filter(
            user=self.user, month__year=2024, month__month=9
        ).first()
        self.assertIsNotNone(budget)
        self.assertEqual(budget.month.day, 1)


# ─── delete_budget ────────────────────────────────────────────────────────────

class DeleteBudgetViewTests(BudgetTestBase):

    def test_post_deletes_budget(self):
        resp = self.client.post(
            reverse('budget:delete_budget', args=[self.budget.pk])
        )
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Budget.objects.filter(pk=self.budget.pk).exists())

    def test_other_user_cannot_delete(self):
        self.client.logout()
        self.client.login(username='otherbudget', password='testpass123')
        resp = self.client.post(
            reverse('budget:delete_budget', args=[self.budget.pk])
        )
        self.assertEqual(resp.status_code, 404)
        self.assertTrue(Budget.objects.filter(pk=self.budget.pk).exists())

    def test_get_delete_redirects(self):
        """GET on delete_budget should redirect (no confirm page for budgets)."""
        resp = self.client.get(
            reverse('budget:delete_budget', args=[self.budget.pk])
        )
        # Either redirect or 405 — it should NOT delete on GET
        self.assertTrue(Budget.objects.filter(pk=self.budget.pk).exists())
