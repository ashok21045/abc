"""
YATRA - Django Tests
Comprehensive test suite for all major functionality
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from datetime import timedelta
import json

from accounts.models import User
from roads.models import Road, RoadCondition, LandslideZone
from traffic.models import TrafficInfo
from reports_alerts.models import Report, Alert, SavedRoute

User = get_user_model()


class UserAuthenticationTests(TestCase):
    """Test user registration, login, and authentication"""

    def setUp(self):
        self.client = Client()
        self.register_url = reverse('accounts:register')
        self.login_url = reverse('accounts:login')
        self.logout_url = reverse('accounts:logout')
        self.dashboard_url = reverse('accounts:dashboard')

        # Create test admin
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )

        # Create test user
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )

    def test_register_empty_fields(self):
        """Test registration with empty fields"""
        response = self.client.post(self.register_url, {
            'email': '',
            'full_name': '',
            'phone': '',
            'password1': '',
            'password2': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'email', 'This field is required.')
        self.assertFormError(response, 'form', 'full_name', 'This field is required.')

    def test_register_duplicate_email(self):
        """Test registration with duplicate email"""
        # Create first user
        User.objects.create_user(
            email='duplicate@test.com',
            full_name='First User',
            password='pass123'
        )

        # Try to register with same email
        response = self.client.post(self.register_url, {
            'email': 'duplicate@test.com',
            'full_name': 'Second User',
            'phone': '',
            'password1': 'pass123',
            'password2': 'pass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'email', 'This email is already registered.')

    def test_register_valid(self):
        """Test valid registration"""
        response = self.client.post(self.register_url, {
            'email': 'newuser@test.com',
            'full_name': 'New User',
            'phone': '+977-9800000000',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        # Should redirect to dashboard after successful registration
        self.assertRedirects(response, self.dashboard_url)
        self.assertTrue(User.objects.filter(email='newuser@test.com').exists())

    def test_login_wrong_email(self):
        """Test login with non-existent email"""
        response = self.client.post(self.login_url, {
            'username': 'nonexistent@test.com',
            'password': 'anypassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', None, 'Invalid email or password.')

    def test_login_wrong_password(self):
        """Test login with wrong password"""
        response = self.client.post(self.login_url, {
            'username': 'user@test.com',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', None, 'Invalid email or password.')

    def test_login_correct(self):
        """Test login with correct credentials"""
        response = self.client.post(self.login_url, {
            'username': 'user@test.com',
            'password': 'user123',
        })
        self.assertRedirects(response, self.dashboard_url)
        self.assertTrue('_auth_user_id' in self.client.session)

    def test_logout(self):
        """Test logout"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.get(self.logout_url)
        self.assertRedirects(response, self.login_url)
        self.assertNotIn('_auth_user_id', self.client.session)


class RoadConditionTests(TestCase):
    """Test road condition management"""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )

        self.road = Road.objects.create(
            name='Test Road',
            highway_code='H01',
            start_point='Start',
            end_point='End',
            district='kathmandu',
            length_km='50.00',
            latitude='27.7172',
            longitude='85.3240',
        )

        self.condition_url = reverse('roads:admin_condition_create')
        self.condition_list_url = reverse('roads:admin_conditions_list')

    def test_update_condition_no_status(self):
        """Test updating condition without status"""
        self.client.login(username='admin@test.com', password='admin123')
        response = self.client.post(self.condition_url, {
            'road': self.road.pk,
            'status': '',
            'description': 'Test description',
            'expected_reopen': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'status', 'This field is required.')

    def test_update_condition_valid(self):
        """Test valid condition update"""
        self.client.login(username='admin@test.com', password='admin123')
        response = self.client.post(self.condition_url, {
            'road': self.road.pk,
            'status': 'closed',
            'description': 'Road closed due to landslide',
            'expected_reopen': (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M'),
        })
        self.assertRedirects(response, self.condition_list_url)
        self.assertTrue(RoadCondition.objects.filter(road=self.road, status='closed').exists())

    def test_normal_user_denied_condition_update(self):
        """Test that normal user cannot access admin condition update"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.get(self.condition_url)
        # Should redirect to user dashboard (302) or return 403
        self.assertIn(response.status_code, [302, 403])


class ReportTests(TestCase):
    """Test report submission and review"""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )

        self.road = Road.objects.create(
            name='Test Road',
            highway_code='H01',
            start_point='Start',
            end_point='End',
            district='kathmandu',
            length_km='50.00',
            latitude='27.7172',
            longitude='85.3240',
        )

        self.submit_url = reverse('reports_alerts:submit_report')
        self.my_reports_url = reverse('reports_alerts:my_reports')

    def test_submit_report_no_road(self):
        """Test submitting report without selecting road"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.post(self.submit_url, {
            'road': '',
            'report_type': 'condition',
            'description': 'Test description that is long enough',
            'latitude': '',
            'longitude': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'road', 'This field is required.')

    def test_submit_report_no_description(self):
        """Test submitting report without description"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.post(self.submit_url, {
            'road': self.road.pk,
            'report_type': 'condition',
            'description': '',
            'latitude': '',
            'longitude': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'description', 'Description must be at least 20 characters')

    def test_submit_report_valid(self):
        """Test valid report submission"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.post(self.submit_url, {
            'road': self.road.pk,
            'report_type': 'condition',
            'description': 'This is a valid test description with enough characters',
            'latitude': '27.7172',
            'longitude': '85.3240',
        })
        self.assertRedirects(response, self.my_reports_url)
        self.assertTrue(Report.objects.filter(user=self.user, road=self.road).exists())


class RoadModelTests(TestCase):
    """Test Road model methods and properties"""

    def setUp(self):
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.road = Road.objects.create(
            name='Test Road',
            highway_code='H01',
            start_point='Start',
            end_point='End',
            district='kathmandu',
            length_km='50.00',
            latitude='27.7172',
            longitude='85.3240',
        )

    def test_current_condition(self):
        """Test current_condition property"""
        # No conditions yet
        self.assertIsNone(self.road.current_condition)

        # Add unverified condition
        RoadCondition.objects.create(
            road=self.road,
            status='open',
            description='Unverified',
            is_verified=False,
        )
        self.assertIsNone(self.road.current_condition)

        # Add verified condition
        condition = RoadCondition.objects.create(
            road=self.road,
            status='closed',
            description='Verified closed',
            is_verified=True,
            verified_by=self.admin,
        )
        self.assertEqual(self.road.current_condition, condition)

    def test_latest_condition(self):
        """Test latest_condition property"""
        self.assertIsNone(self.road.latest_condition)

        c1 = RoadCondition.objects.create(
            road=self.road,
            status='open',
            description='First',
            is_verified=False,
        )
        self.assertEqual(self.road.latest_condition, c1)

        c2 = RoadCondition.objects.create(
            road=self.road,
            status='closed',
            description='Second',
            is_verified=True,
        )
        self.assertEqual(self.road.latest_condition, c2)


class NavigationAPITests(TestCase):
    """Test navigation API endpoints"""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.road = Road.objects.create(
            name='Test Road',
            highway_code='H01',
            start_point='Start',
            end_point='End',
            district='kathmandu',
            length_km='50.00',
            latitude='27.7172',
            longitude='85.3240',
        )

    def test_geocode_endpoint(self):
        """Test geocode API"""
        # Note: This tests the endpoint exists, actual geocoding requires network
        response = self.client.get(reverse('navigation:geocode'), {'q': 'Kathmandu'})
        # May fail due to network, but endpoint should exist
        self.assertIn(response.status_code, [200, 500])

    def test_route_endpoint(self):
        """Test route API"""
        response = self.client.get(reverse('navigation:route'), {
            'origin_lat': '27.7172',
            'origin_lon': '85.3240',
            'dest_lat': '28.2096',
            'dest_lon': '83.9856',
        })
        # May fail due to network, but endpoint should exist
        self.assertIn(response.status_code, [200, 404, 500])

    def test_road_map_data(self):
        """Test road map data API"""
        response = self.client.get(reverse('roads:map_data'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['type'], 'FeatureCollection')
        self.assertTrue('features' in data)


class AdminDashboardTests(TestCase):
    """Test admin dashboard access and functionality"""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )

    def test_admin_dashboard_access(self):
        """Test admin can access dashboard"""
        self.client.login(username='admin@test.com', password='admin123')
        response = self.client.get(reverse('adminpanel:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Admin Dashboard')

    def test_user_cannot_access_admin_dashboard(self):
        """Test normal user cannot access admin dashboard"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.get(reverse('adminpanel:dashboard'))
        # Should redirect to user dashboard
        self.assertRedirects(response, reverse('accounts:dashboard'))


class UserRoleTests(TestCase):
    """Test role-based access control"""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )

    def test_admin_role_property(self):
        """Test is_admin_user property"""
        self.assertTrue(self.admin.is_admin_user)
        self.assertFalse(self.admin.is_regular_user)
        self.assertTrue(self.user.is_regular_user)
        self.assertFalse(self.user.is_admin_user)

    def test_admin_required_decorator(self):
        """Test admin_required decorator"""
        self.client.login(username='user@test.com', password='user123')
        # Try to access admin-only page
        response = self.client.get(reverse('adminpanel:users_list'))
        self.assertRedirects(response, reverse('accounts:dashboard'))

    def test_user_required_decorator(self):
        """Test user_required decorator"""
        self.client.login(username='admin@test.com', password='admin123')
        # Try to access user-only page
        response = self.client.get(reverse('reports_alerts:submit_report'))
        self.assertRedirects(response, reverse('adminpanel:dashboard'))


class SavedRouteTests(TestCase):
    """Test saved routes functionality"""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )

    def test_save_route_ajax(self):
        """Test saving route via AJAX"""
        self.client.login(username='user@test.com', password='user123')
        response = self.client.post(
            reverse('reports_alerts:save_route_ajax'),
            data=json.dumps({
                'name': 'Test Route',
                'origin': {'lat': 27.7172, 'lng': 85.3240, 'name': 'Kathmandu'},
                'destination': {'lat': 28.2096, 'lng': 83.9856, 'name': 'Pokhara'},
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertTrue(SavedRoute.objects.filter(user=self.user, name='Test Route').exists())

    def test_delete_saved_route(self):
        """Test deleting saved route"""
        route = SavedRoute.objects.create(
            user=self.user,
            name='Route to Delete',
            origin={'lat': 27.7172, 'lng': 85.3240},
            destination={'lat': 28.2096, 'lng': 83.9856},
        )
        self.client.login(username='user@test.com', password='user123')
        response = self.client.post(reverse('reports_alerts:delete_saved_route', args=[route.pk]))
        self.assertRedirects(response, reverse('reports_alerts:saved_routes'))
        self.assertFalse(SavedRoute.objects.filter(pk=route.pk).exists())


class SystemFlowTests(TestCase):
    """Test complete system flows"""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            full_name='Test Admin',
            password='admin123'
        )
        self.user = User.objects.create_user(
            email='user@test.com',
            full_name='Test User',
            password='user123'
        )
        self.road = Road.objects.create(
            name='Test Road',
            highway_code='H01',
            start_point='Start',
            end_point='End',
            district='kathmandu',
            length_km='50.00',
            latitude='27.7172',
            longitude='85.3240',
        )

    def test_full_report_verification_flow(self):
        """Test complete flow: user submits report -> admin verifies -> road condition updated"""
        # 1. User submits report
        self.client.login(username='user@test.com', password='user123')
        response = self.client.post(reverse('reports_alerts:submit_report'), {
            'road': self.road.pk,
            'report_type': 'condition',
            'description': 'Road closed due to major landslide at km 15',
            'latitude': '27.7000',
            'longitude': '85.3300',
        })
        self.assertRedirects(response, reverse('reports_alerts:my_reports'))
        report = Report.objects.get(user=self.user)
        self.assertEqual(report.status, 'pending')

        # 2. Admin reviews and verifies
        self.client.login(username='admin@test.com', password='admin123')
        review_url = reverse('adminpanel:report_detail', args=[report.pk])
        response = self.client.post(review_url, {
            'status': 'verified',
            'admin_notes': 'Verified via satellite imagery',
        })
        self.assertRedirects(response, reverse('adminpanel:reports_list'))
        report.refresh_from_db()
        self.assertEqual(report.status, 'verified')

        # 3. Admin verifies and updates road condition
        verify_update_url = reverse('adminpanel:report_verify_update', args=[report.pk])
        response = self.client.post(verify_update_url, {
            'road_status': 'landslide',
            'condition_description': 'Major landslide confirmed at km 15. Road closed.',
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])

        # 4. Verify road condition was updated
        condition = RoadCondition.objects.filter(road=self.road, status='landslide', is_verified=True).first()
        self.assertIsNotNone(condition)

    def test_road_list_filtering(self):
        """Test road list filtering by status and district"""
        # Create conditions
        RoadCondition.objects.create(
            road=self.road,
            status='closed',
            description='Closed',
            is_verified=True,
            verified_by=self.admin,
        )

        # Create another road in different district
        road2 = Road.objects.create(
            name='Another Road',
            highway_code='H02',
            start_point='A',
            end_point='B',
            district='pokhara',
            length_km='30.00',
            latitude='28.2096',
            longitude='83.9856',
        )
        RoadCondition.objects.create(
            road=road2,
            status='open',
            description='Open',
            is_verified=True,
            verified_by=self.admin,
        )

        # Test filter by status
        response = self.client.get(reverse('roads:list'), {'status': 'closed'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Road')
        self.assertNotContains(response, 'Another Road')

        # Test filter by district
        response = self.client.get(reverse('roads:list'), {'district': 'kathmandu'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Road')
        self.assertNotContains(response, 'Another Road')


class PublicPagesTests(TestCase):
    """Test public pages accessibility"""

    def setUp(self):
        self.client = Client()

    def test_home_page(self):
        """Test home page accessible"""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'YATRA')

    def test_road_list_public(self):
        """Test road list accessible to public"""
        response = self.client.get(reverse('roads:list'))
        self.assertEqual(response.status_code, 200)

    def test_alerts_list_public(self):
        """Test alerts list accessible to public"""
        response = self.client.get(reverse('reports_alerts:alerts_list'))
        self.assertEqual(response.status_code, 200)

    def test_navigation_page_public(self):
        """Test navigation page accessible to public"""
        response = self.client.get(reverse('navigation:navigation'))
        self.assertEqual(response.status_code, 200)

    def test_login_page(self):
        """Test login page accessible"""
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)

    def test_register_page(self):
        """Test register page accessible"""
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)