from datetime import timedelta

from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from .admin import PickupRequestAdmin
from .models import PickupRequest
from .roles import COLLECTOR_GROUP, add_to_group

User = get_user_model()


class ResidentPickupTests(TestCase):
    def setUp(self):
        self.resident = User.objects.create_user(
            username='resident1', email='resident1@example.com', password='Xk9pQz2LmW7v'
        )
        self.other_resident = User.objects.create_user(
            username='resident2', email='resident2@example.com', password='Xk9pQz2LmW7v'
        )

    def test_request_pickup_requires_login(self):
        response = self.client.get(reverse('request_pickup'))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('request_pickup')}"
        )

    def test_request_pickup_rejects_past_date(self):
        self.client.force_login(self.resident)
        yesterday = timezone.localdate() - timedelta(days=1)
        response = self.client.post(
            reverse('request_pickup'),
            {
                'address': '12 Cairo Road',
                'waste_type': 'household',
                'preferred_date': yesterday.isoformat(),
                'notes': 'Leave by gate',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('preferred_date', response.context['form'].errors)
        self.assertEqual(PickupRequest.objects.count(), 0)

    def test_request_pickup_creates_request_for_logged_in_user(self):
        self.client.force_login(self.resident)
        tomorrow = timezone.localdate() + timedelta(days=1)
        response = self.client.post(
            reverse('request_pickup'),
            {
                'address': '12 Cairo Road',
                'waste_type': 'recyclable',
                'preferred_date': tomorrow.isoformat(),
                'notes': 'Blue bins',
            },
        )
        self.assertRedirects(response, reverse('my_requests'))
        pickup = PickupRequest.objects.get()
        self.assertEqual(pickup.resident, self.resident)
        self.assertEqual(pickup.status, 'pending')
        self.assertEqual(pickup.waste_type, 'recyclable')

    def test_my_requests_only_lists_own_requests(self):
        today = timezone.localdate()
        PickupRequest.objects.create(
            resident=self.resident,
            address='My House 101',
            waste_type='household',
            preferred_date=today,
        )
        PickupRequest.objects.create(
            resident=self.other_resident,
            address='Other House 999',
            waste_type='organic',
            preferred_date=today,
        )
        self.client.force_login(self.resident)
        response = self.client.get(reverse('my_requests'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My House 101')
        self.assertNotContains(response, 'Other House 999')


class CollectorDashboardTests(TestCase):
    def setUp(self):
        self.resident = User.objects.create_user(
            username='resident1', email='resident1@example.com', password='Xk9pQz2LmW7v'
        )
        self.collector = User.objects.create_user(
            username='collector1', email='collector1@example.com', password='Xk9pQz2LmW7v'
        )
        add_to_group(self.collector, COLLECTOR_GROUP)
        self.other_collector = User.objects.create_user(
            username='collector2', email='collector2@example.com', password='Xk9pQz2LmW7v'
        )
        add_to_group(self.other_collector, COLLECTOR_GROUP)

    def test_collector_dashboard_denies_non_collector_with_403(self):
        self.client.force_login(self.resident)
        response = self.client.get(reverse('collector_dashboard'))
        self.assertEqual(response.status_code, 403)

    def test_collector_dashboard_lists_only_own_assigned_pickups(self):
        today = timezone.localdate()
        PickupRequest.objects.create(
            resident=self.resident,
            collector=self.collector,
            address='Assigned Here',
            waste_type='household',
            preferred_date=today + timedelta(days=1),
            status='assigned',
        )
        PickupRequest.objects.create(
            resident=self.resident,
            collector=self.collector,
            address='Already Done',
            waste_type='household',
            preferred_date=today,
            status='completed',
        )
        PickupRequest.objects.create(
            resident=self.resident,
            collector=self.other_collector,
            address='Other Collector Pickup',
            waste_type='organic',
            preferred_date=today,
            status='assigned',
        )

        self.client.force_login(self.collector)
        response = self.client.get(reverse('collector_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Assigned Here')
        self.assertNotContains(response, 'Already Done')
        self.assertNotContains(response, 'Other Collector Pickup')

    def test_mark_completed_requires_post_and_collector_role(self):
        pickup = PickupRequest.objects.create(
            resident=self.resident,
            collector=self.collector,
            address='12 Cairo Road',
            waste_type='household',
            preferred_date=timezone.localdate(),
            status='assigned',
        )
        url = reverse('mark_completed', args=[pickup.pk])

        self.client.force_login(self.resident)
        self.assertEqual(self.client.post(url).status_code, 403)

        self.client.force_login(self.collector)
        self.assertEqual(self.client.get(url).status_code, 405)

        response = self.client.post(url)
        self.assertRedirects(response, reverse('collector_dashboard'))
        pickup.refresh_from_db()
        self.assertEqual(pickup.status, 'completed')

    def test_mark_completed_does_not_overwrite_missed_pickup(self):
        pickup = PickupRequest.objects.create(
            resident=self.resident,
            collector=self.collector,
            address='12 Cairo Road',
            waste_type='household',
            preferred_date=timezone.localdate(),
            status='missed',
        )
        self.client.force_login(self.collector)
        response = self.client.post(reverse('mark_completed', args=[pickup.pk]))
        self.assertRedirects(response, reverse('collector_dashboard'))
        pickup.refresh_from_db()
        self.assertEqual(pickup.status, 'missed')


class PickupAdminAndProxyTests(TestCase):
    def setUp(self):
        self.resident = User.objects.create_user(
            username='resident1', password='Xk9pQz2LmW7v'
        )
        self.collector = User.objects.create_user(
            username='collector1', password='Xk9pQz2LmW7v'
        )
        add_to_group(self.collector, COLLECTOR_GROUP)
        self.admin = User.objects.create_superuser(
            username='admin1', password='Xk9pQz2LmW7v'
        )

    def test_admin_save_model_toggles_assigned_and_pending_status(self):
        model_admin = PickupRequestAdmin(PickupRequest, AdminSite())
        request = RequestFactory().post('/admin/')
        request.user = self.admin

        pickup = PickupRequest(
            resident=self.resident,
            collector=self.collector,
            address='10 Independence Ave',
            waste_type='household',
            preferred_date=timezone.localdate(),
            status='pending',
        )
        model_admin.save_model(request, pickup, form=None, change=False)
        self.assertEqual(pickup.status, 'assigned')

        pickup.collector = None
        model_admin.save_model(request, pickup, form=None, change=True)
        self.assertEqual(pickup.status, 'pending')

    def test_reverse_proxy_prefix_middleware_updates_urls(self):
        response = self.client.get(
            reverse('home'), HTTP_X_SCRIPT_NAME='/garbage-collection-app'
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/garbage-collection-app/accounts/login/"')
        self.assertContains(response, 'href="/garbage-collection-app/accounts/signup/"')

        redirect_resp = self.client.get(
            reverse('request_pickup'), HTTP_X_SCRIPT_NAME='/garbage-collection-app'
        )
        self.assertEqual(redirect_resp.status_code, 302)
        self.assertEqual(
            redirect_resp['Location'],
            '/garbage-collection-app/accounts/login/?next=/garbage-collection-app/pickups/request/',
        )
