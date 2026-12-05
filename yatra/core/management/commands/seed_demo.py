"""
YATRA - Seed Demo Data Management Command
Creates comprehensive demo data for development and testing:
- 1 admin user (admin@yatra.com)
- 2 regular users
- ~10 real Nepali highway sections with coordinates
- Road conditions, traffic levels, landslide zones
- Reports and alerts
All data is clearly marked as demo data.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta
import random

from accounts.models import User
from roads.models import Road, RoadCondition, LandslideZone
from traffic.models import TrafficInfo
from reports_alerts.models import Report, Alert, SavedRoute

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with demo data for YATRA Nepal road navigation system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )
        parser.add_argument(
            '--users-only',
            action='store_true',
            help='Only create users',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            self.clear_data()

        if options['users_only']:
            self.create_users()
        else:
            self.create_full_dataset()

        self.stdout.write(self.style.SUCCESS('\n✓ Demo data seeded successfully!'))
        self.stdout.write('Demo Accounts:')
        self.stdout.write('  Admin: admin@yatra.com / admin123')
        self.stdout.write('  User 1: user1@yatra.com / user123')
        self.stdout.write('  User 2: user2@yatra.com / user123')

    def clear_data(self):
        """Clear all demo data"""
        models_to_clear = [
            SavedRoute, Alert, Report, TrafficInfo, LandslideZone,
            RoadCondition, Road, User
        ]
        for model in models_to_clear:
            model.objects.all().delete()

    def create_users(self):
        """Create demo users"""
        self.stdout.write('Creating users...')

        # Admin user
        admin, created = User.objects.get_or_create(
            email='admin@yatra.com',
            defaults={
                'full_name': 'YATRA Admin',
                'phone': '+977-9800000000',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write('  ✓ Created admin: admin@yatra.com')

        # Regular user 1
        user1, created = User.objects.get_or_create(
            email='user1@yatra.com',
            defaults={
                'full_name': 'Ram Bahadur Shrestha',
                'phone': '+977-9841234567',
                'role': 'user',
            }
        )
        if created:
            user1.set_password('user123')
            user1.save()
            self.stdout.write('  ✓ Created user: user1@yatra.com')

        # Regular user 2
        user2, created = User.objects.get_or_create(
            email='user2@yatra.com',
            defaults={
                'full_name': 'Sita Devi Gurung',
                'phone': '+977-9857654321',
                'role': 'user',
            }
        )
        if created:
            user2.set_password('user123')
            user2.save()
            self.stdout.write('  ✓ Created user: user2@yatra.com')

    def create_full_dataset(self):
        """Create complete demo dataset"""
        self.stdout.write('Creating full demo dataset...')

        # Create users first
        self.create_users()

        admin = User.objects.get(email='admin@yatra.com')
        user1 = User.objects.get(email='user1@yatra.com')
        user2 = User.objects.get(email='user2@yatra.com')

        # Create Nepali roads with real coordinates
        self.stdout.write('Creating roads...')
        roads_data = [
            {
                'name': 'Narayanghat - Mugling Section',
                'highway_code': 'H04',
                'start_point': 'Narayanghat',
                'end_point': 'Mugling',
                'district': 'chitwan',
                'length_km': '36.50',
                'latitude': '27.9523',
                'longitude': '84.4200',
                'start_latitude': '27.9800',
                'start_longitude': '84.4300',
                'end_latitude': '27.9200',
                'end_longitude': '84.4100',
            },
            {
                'name': 'Kathmandu - Pokhara (Prithvi Highway)',
                'highway_code': 'H04',
                'start_point': 'Kathmandu',
                'end_point': 'Pokhara',
                'district': 'kaski',
                'length_km': '200.00',
                'latitude': '28.0000',
                'longitude': '84.2000',
                'start_latitude': '27.7172',
                'start_longitude': '85.3240',
                'end_latitude': '28.2096',
                'end_longitude': '83.9856',
            },
            {
                'name': 'Mugling - Kathmandu Section',
                'highway_code': 'H04',
                'start_point': 'Mugling',
                'end_point': 'Kathmandu',
                'district': 'dhading',
                'length_km': '95.00',
                'latitude': '27.8500',
                'longitude': '84.7000',
                'start_latitude': '27.9200',
                'start_longitude': '84.4100',
                'end_latitude': '27.7172',
                'end_longitude': '85.3240',
            },
            {
                'name': 'Butwal - Bhairahawa Section',
                'highway_code': 'H05',
                'start_point': 'Butwal',
                'end_point': 'Bhairahawa',
                'district': 'rupandehi',
                'length_km': '22.00',
                'latitude': '27.5500',
                'longitude': '83.4500',
                'start_latitude': '27.7000',
                'start_longitude': '83.4500',
                'end_latitude': '27.5000',
                'end_longitude': '83.4500',
            },
            {
                'name': 'Pokhara - Baglung Section',
                'highway_code': 'H04',
                'start_point': 'Pokhara',
                'end_point': 'Baglung',
                'district': 'baglung',
                'length_km': '72.00',
                'latitude': '28.1000',
                'longitude': '83.6000',
                'start_latitude': '28.2096',
                'start_longitude': '83.9856',
                'end_latitude': '28.2700',
                'end_longitude': '83.6000',
            },
            {
                'name': 'Kathmandu - Bhaktapur (Arniko Highway)',
                'highway_code': 'H03',
                'start_point': 'Kathmandu',
                'end_point': 'Bhaktapur',
                'district': 'bhaktapur',
                'length_km': '13.00',
                'latitude': '27.6800',
                'longitude': '85.4000',
                'start_latitude': '27.7172',
                'start_longitude': '85.3240',
                'end_latitude': '27.6700',
                'end_longitude': '85.4300',
            },
            {
                'name': 'Hetauda - Narayanghat (Tribhuvan Highway)',
                'highway_code': 'H02',
                'start_point': 'Hetauda',
                'end_point': 'Narayanghat',
                'district': 'makawanpur',
                'length_km': '65.00',
                'latitude': '27.4500',
                'longitude': '84.9000',
                'start_latitude': '27.4200',
                'start_longitude': '85.0300',
                'end_latitude': '27.9800',
                'end_longitude': '84.4300',
            },
            {
                'name': 'Bardibas - Sindhuli - Kathmandu (BP Highway)',
                'highway_code': 'H08',
                'start_point': 'Bardibas',
                'end_point': 'Kathmandu',
                'district': 'sindhuli',
                'length_km': '158.00',
                'latitude': '27.1500',
                'longitude': '85.6500',
                'start_latitude': '26.9000',
                'start_longitude': '85.9500',
                'end_latitude': '27.7172',
                'end_longitude': '85.3240',
            },
            {
                'name': 'Surkhet - Jumla (Karnali Highway)',
                'highway_code': 'H12',
                'start_point': 'Surkhet',
                'end_point': 'Jumla',
                'district': 'other',
                'length_km': '238.00',
                'latitude': '28.9000',
                'longitude': '81.8000',
                'start_latitude': '28.6000',
                'start_longitude': '81.5500',
                'end_latitude': '29.2700',
                'end_longitude': '82.1800',
            },
            {
                'name': 'Dharan - Itahari - Biratnagar (Mahananda Highway)',
                'highway_code': 'H09',
                'start_point': 'Dharan',
                'end_point': 'Biratnagar',
                'district': 'sunsari',
                'length_km': '45.00',
                'latitude': '26.6500',
                'longitude': '87.2800',
                'start_latitude': '26.8000',
                'start_longitude': '87.2800',
                'end_latitude': '26.4500',
                'end_longitude': '87.2700',
            },
        ]

        created_roads = []
        for rd in roads_data:
            road, created = Road.objects.get_or_create(
                name=rd['name'],
                defaults={**rd, 'is_active': True}
            )
            created_roads.append(road)
            if created:
                self.stdout.write(f'  ✓ Created road: {road.name}')

        # Create road conditions
        self.stdout.write('Creating road conditions...')
        statuses = ['open', 'congested', 'under_construction', 'closed', 'landslide']
        descriptions = {
            'open': 'Road is clear and open for normal traffic. No obstructions reported.',
            'congested': 'Heavy traffic due to peak hour and construction work. Expect 30-45 min delays.',
            'under_construction': 'Road widening work in progress. Single lane traffic with flagman control.',
            'closed': 'Road completely blocked due to major landslide. Alternate route via H03 recommended.',
            'landslide': 'Active landslide at km 15. One lane open with caution. Geologists on site.',
        }

        for road in created_roads:
            # Each road gets 2-3 condition updates
            for i in range(random.randint(2, 3)):
                status = random.choice(statuses)
                days_ago = random.randint(0, 30)
                reported_at = timezone.now() - timedelta(days=days_ago)

                expected_reopen = None
                if status in ['closed', 'landslide']:
                    expected_reopen = reported_at + timedelta(days=random.randint(1, 7))

                condition = RoadCondition.objects.create(
                    road=road,
                    status=status,
                    description=descriptions.get(status, 'Demo condition update.') + f' [DEMO DATA]',
                    reported_at=reported_at,
                    expected_reopen=expected_reopen,
                    verified_by=admin if random.random() > 0.3 else None,
                    is_verified=random.random() > 0.3,
                )
                if not condition.is_verified:
                    condition.verified_by = None
                    condition.save()

        # Create traffic info
        self.stdout.write('Creating traffic information...')
        traffic_levels = ['low', 'moderate', 'heavy']
        for road in created_roads:
            TrafficInfo.objects.get_or_create(
                road=road,
                defaults={
                    'level': random.choice(traffic_levels),
                    'updated_by': admin,
                    'notes': f'Demo traffic data for {road.name}. Updated automatically. [DEMO DATA]',
                }
            )

        # Create landslide zones
        self.stdout.write('Creating landslide zones...')
        landslide_data = [
            {'road_idx': 0, 'name': 'Kalikhola, km 15', 'lat': '27.9400', 'lng': '84.4150', 'severity': 'high', 'status': 'active'},
            {'road_idx': 0, 'name': 'Jyamire, km 8', 'lat': '27.9600', 'lng': '84.4250', 'severity': 'medium', 'status': 'monitoring'},
            {'road_idx': 1, 'name': 'Malekhu, km 45', 'lat': '27.8800', 'lng': '84.5500', 'severity': 'critical', 'status': 'active'},
            {'road_idx': 1, 'name': 'Gajuri, km 62', 'lat': '27.8200', 'lng': '84.6500', 'severity': 'high', 'status': 'active'},
            {'road_idx': 2, 'name': 'Kurintar, km 12', 'lat': '27.9000', 'lng': '84.4800', 'severity': 'medium', 'status': 'cleared'},
            {'road_idx': 3, 'name': 'Tinau River, km 5', 'lat': '27.6800', 'lng': '83.4500', 'severity': 'low', 'status': 'monitoring'},
            {'road_idx': 4, 'name': 'Kahu Khola, km 28', 'lat': '28.1500', 'lng': '83.7500', 'severity': 'high', 'status': 'active'},
            {'road_idx': 5, 'name': 'Sallaghari, km 3', 'lat': '27.6800', 'lng': '85.4100', 'severity': 'low', 'status': 'cleared'},
            {'road_idx': 6, 'name': 'Daman, km 22', 'lat': '27.5800', 'lng': '84.8500', 'severity': 'critical', 'status': 'active'},
            {'road_idx': 7, 'name': 'Sindhuli Gadhi, km 40', 'lat': '27.2800', 'lng': '85.8500', 'severity': 'high', 'status': 'active'},
            {'road_idx': 8, 'name': 'Dailekh Pass, km 120', 'lat': '28.8500', 'lng': '81.7500', 'severity': 'critical', 'status': 'active'},
        ]

        for ld in landslide_data:
            if ld['road_idx'] < len(created_roads):
                road = created_roads[ld['road_idx']]
                LandslideZone.objects.get_or_create(
                    road=road,
                    location_name=ld['name'],
                    defaults={
                        'latitude': ld['lat'],
                        'longitude': ld['lng'],
                        'severity': ld['severity'],
                        'status': ld['status'],
                        'description': f'Demo landslide zone at {ld["name"]}. [DEMO DATA]',
                    }
                )

        # Create reports
        self.stdout.write('Creating user reports...')
        report_types = ['condition', 'traffic', 'landslide', 'hazard', 'other']
        report_descriptions = [
            'Large pothole near the bridge at km 12. Very dangerous for motorcycles.',
            'Heavy traffic jam starting from 5 PM. Takes 2 hours to cross this section.',
            'Small landslide debris on road shoulder. One lane partially blocked.',
            'Fallen tree blocking right lane near km 8. Traffic police on site.',
            'Road surface damaged due to recent rains. Multiple cracks and potholes.',
            'Construction work causing 30-minute delays. No proper signage.',
            'Water logging at km 22 after heavy rain. Vehicles struggling to pass.',
            'Loose gravel on sharp curve at km 35. Very slippery for two-wheelers.',
        ]

        for user in [user1, user2]:
            for _ in range(random.randint(3, 5)):
                road = random.choice(created_roads)
                report_type = random.choice(report_types)
                desc = random.choice(report_descriptions) + ' [DEMO REPORT]'
                status = random.choice(['pending', 'verified', 'rejected'])
                days_ago = random.randint(0, 14)
                created_at = timezone.now() - timedelta(days=days_ago)

                report = Report.objects.create(
                    user=user,
                    road=road,
                    report_type=report_type,
                    description=desc,
                    status=status,
                    created_at=created_at,
                )

                if status != 'pending':
                    report.reviewed_by = admin
                    report.reviewed_at = created_at + timedelta(hours=random.randint(1, 48))
                    report.admin_notes = f'Reviewed by admin. [DEMO DATA]'
                    report.save()

        # Create alerts
        self.stdout.write('Creating alerts...')
        alert_data = [
            {
                'road_idx': 0,
                'title': 'Major Landslide at Kalikhola',
                'message': 'A major landslide has blocked the Narayanghat-Mugling highway at Kalikhola (km 15). Road completely closed. Use alternate route via H03 (Kathmandu-Hetauda-Narayanghat). Expected clearance: 48-72 hours.',
                'severity': 'critical',
            },
            {
                'road_idx': 1,
                'title': 'Heavy Traffic Advisory - Prithvi Highway',
                'message': 'Severe congestion on Prithvi Highway (Kathmandu-Pokhara) due to weekend holiday traffic. Expect 2-3 hour delays between Naubise and Mugling. Plan travel accordingly.',
                'severity': 'warning',
            },
            {
                'road_idx': 2,
                'title': 'Road Construction Notice - Mugling-Kathmandu',
                'message': 'Road widening work in progress between km 10-25. Single lane traffic with 20-minute wait times. Work hours: 8 AM - 6 PM daily. Expected completion: 3 months.',
                'severity': 'info',
            },
            {
                'road_idx': 3,
                'title': 'Flood Warning - Butwal-Bhairahawa',
                'message': 'Tinau River water level rising. Low-lying sections of highway may flood. Avoid travel during heavy rain. Monitor local news for updates.',
                'severity': 'warning',
            },
            {
                'road_idx': 4,
                'title': 'Landslide Cleared - Pokhara-Baglung',
                'message': 'The landslide at Kahu Khola (km 28) has been cleared. Both lanes now open. Traffic flowing normally. Thank you for your patience.',
                'severity': 'info',
            },
        ]

        for ad in alert_data:
            if ad['road_idx'] < len(created_roads):
                road = created_roads[ad['road_idx']]
                expires = timezone.now() + timedelta(days=random.randint(1, 30))
                Alert.objects.get_or_create(
                    road=road,
                    title=ad['title'],
                    defaults={
                        'message': ad['message'] + ' [DEMO ALERT]',
                        'severity': ad['severity'],
                        'created_by': admin,
                        'is_active': True,
                        'expires_at': expires,
                    }
                )

        # Create saved routes
        self.stdout.write('Creating saved routes...')
        saved_routes_data = [
            {'user': user1, 'name': 'Home to Office', 'origin': {'lat': 27.7172, 'lng': 85.3240, 'name': 'Kathmandu'}, 'destination': {'lat': 27.6800, 'lng': 85.4300, 'name': 'Bhaktapur'}},
            {'user': user1, 'name': 'Kathmandu to Pokhara', 'origin': {'lat': 27.7172, 'lng': 85.3240, 'name': 'Kathmandu'}, 'destination': {'lat': 28.2096, 'lng': 83.9856, 'name': 'Pokhara'}},
            {'user': user2, 'name': 'Weekend Trip', 'origin': {'lat': 27.9800, 'lng': 84.4300, 'name': 'Narayanghat'}, 'destination': {'lat': 27.9200, 'lng': 84.4100, 'name': 'Mugling'}},
        ]

        for sr in saved_routes_data:
            SavedRoute.objects.get_or_create(
                user=sr['user'],
                name=sr['name'],
                defaults={
                    'origin': sr['origin'],
                    'destination': sr['destination'],
                }
            )

        self.stdout.write(self.style.SUCCESS('\nAll demo data created successfully!'))
        self.stdout.write(f'Created {len(created_roads)} roads')
        self.stdout.write(f'Created {RoadCondition.objects.count()} road conditions')
        self.stdout.write(f'Created {TrafficInfo.objects.count()} traffic records')
        self.stdout.write(f'Created {LandslideZone.objects.count()} landslide zones')
        self.stdout.write(f'Created {Report.objects.count()} reports')
        self.stdout.write(f'Created {Alert.objects.count()} alerts')
        self.stdout.write(f'Created {SavedRoute.objects.count()} saved routes')