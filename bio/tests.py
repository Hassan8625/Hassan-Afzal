from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from bio.models import Bio
from education.models import Education
from skills.models import Skill
import json

class PortfolioRealTimeEditorTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        # The CRUD API requires an authenticated staff session (admin_required) —
        # log in as the site's admin account before exercising the mutating endpoints.
        self.admin_user = User.objects.create_superuser(username='testadmin', password='testpass123', email='admin@example.com')
        self.client.login(username='testadmin', password='testpass123')

        # Seed initial bio
        self.bio = Bio.objects.create(
            name="Hassan Afzal",
            job_title="Developer",
            description="Software Engineering student.",
            email="F2023266312@umt.edu.pk",
            phone="0301-8448625",
            city="Lahore"
        )
        # Seed initial education
        self.edu = Education.objects.create(
            degree="BS CS",
            institution="UMT",
            start_date="2023",
            end_date="2027",
            description="Testing education",
            order=1
        )

    def test_portfolio_index_loads(self):
        """Index page loads successfully."""
        response = self.client.get(reverse('portfolio_index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hassan Afzal")

    def test_update_bio_api_json(self):
        """Bio updates via partial JSON payload."""
        data = {'name': 'Hassan Afzal Modified', 'job_title': 'Lead Developer'}
        response = self.client.post(
            reverse('update_bio_api'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify model updated
        self.bio.refresh_from_db()
        self.assertEqual(self.bio.name, "Hassan Afzal Modified")
        self.assertEqual(self.bio.job_title, "Lead Developer")

    def test_education_api_create(self):
        """Create new education record."""
        data = {
            'degree': 'MS CS',
            'institution': 'UMT Lahore',
            'start_date': '2027',
            'end_date': '2029',
            'description': 'Advanced computational biology and software architecture.',
            'order': 2
        }
        response = self.client.post(reverse('education_api_create'), data=data)
        self.assertEqual(response.status_code, 200)
        
        # Check database
        self.assertTrue(Education.objects.filter(degree='MS CS').exists())

    def test_education_api_update(self):
        """Update existing education record."""
        data = {
            'degree': 'BS Computer Science (Honors)',
            'institution': 'UMT',
            'start_date': '2023',
            'end_date': '2027',
            'description': 'Updated description',
            'order': 1
        }
        response = self.client.post(reverse('education_api_detail', kwargs={'id': self.edu.id}), data=data)
        self.assertEqual(response.status_code, 200)
        
        self.edu.refresh_from_db()
        self.assertEqual(self.edu.degree, 'BS Computer Science (Honors)')
        self.assertEqual(self.edu.description, 'Updated description')

    def test_education_api_delete(self):
        """Delete an education record."""
        response = self.client.delete(reverse('education_api_detail', kwargs={'id': self.edu.id}))
        self.assertEqual(response.status_code, 200)
        
        # Verify record is deleted
        self.assertFalse(Education.objects.filter(id=self.edu.id).exists())

    def test_delete_skill_category_api(self):
        """Delete entire skill category."""
        # Seed test skills
        Skill.objects.create(name="Test Skill 1", category="Database", proficiency=80, icon="code")
        Skill.objects.create(name="Test Skill 2", category="Database", proficiency=90, icon="code")
        
        data = {'category': 'Database'}
        response = self.client.post(
            reverse('delete_skill_category_api'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify both skills are deleted
        self.assertFalse(Skill.objects.filter(category='Database').exists())

    def test_education_api_rejects_unauthenticated_requests(self):
        """The CRUD API must reject requests with no admin session (the bug this was fixing)."""
        anonymous_client = Client()
        response = anonymous_client.post(reverse('education_api_create'), data={
            'degree': 'Should Not Be Created',
            'institution': 'N/A',
            'start_date': '2030',
            'end_date': '2031',
            'order': 99
        })
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Education.objects.filter(degree='Should Not Be Created').exists())

    def test_login_api_wrong_password_rejected(self):
        anonymous_client = Client()
        response = anonymous_client.post(
            reverse('login_api'),
            data=json.dumps({'password': 'definitely-wrong'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 403)

    def test_login_api_correct_password_grants_session(self):
        anonymous_client = Client()
        login_response = anonymous_client.post(
            reverse('login_api'),
            data=json.dumps({'password': 'testpass123'}),
            content_type='application/json'
        )
        self.assertEqual(login_response.status_code, 200)

        # The now-authenticated client should be able to reach a mutating endpoint
        api_response = anonymous_client.post(reverse('education_api_create'), data={
            'degree': 'MS Software Engineering',
            'institution': 'UMT Lahore',
            'start_date': '2028',
            'end_date': '2030',
            'order': 3
        })
        self.assertEqual(api_response.status_code, 200)
        self.assertTrue(Education.objects.filter(degree='MS Software Engineering').exists())

    def test_login_rotates_csrf_token_and_new_token_is_required(self):
        """
        Django's auth_login() rotates the CSRF token (token-fixation prevention).
        The default test Client doesn't enforce CSRF, which would hide this — use
        a real CSRF-enforcing client to prove the rotated token from the login
        response is what the frontend must adopt for it to keep working.
        """
        csrf_client = Client(enforce_csrf_checks=True)
        get_resp = csrf_client.get(reverse('portfolio_index'))
        old_token = get_resp.cookies['csrftoken'].value

        login_resp = csrf_client.post(
            reverse('login_api'),
            data=json.dumps({'password': 'testpass123'}),
            content_type='application/json',
            HTTP_X_CSRFTOKEN=old_token
        )
        self.assertEqual(login_resp.status_code, 200)
        new_token = json.loads(login_resp.content)['csrf_token']

        # Using the stale pre-login token must now fail
        stale_response = csrf_client.post(
            reverse('education_api_create'),
            data={'degree': 'Should Fail', 'institution': 'N/A', 'start_date': '2030', 'end_date': '2031', 'order': 6},
            HTTP_X_CSRFTOKEN=old_token
        )
        self.assertEqual(stale_response.status_code, 403)

        # The freshly rotated token must be accepted
        create_resp = csrf_client.post(
            reverse('education_api_create'),
            data={'degree': 'PhD Computer Science', 'institution': 'UMT', 'start_date': '2031', 'end_date': '2035', 'order': 5},
            HTTP_X_CSRFTOKEN=new_token
        )
        self.assertEqual(create_resp.status_code, 200)
        self.assertTrue(Education.objects.filter(degree='PhD Computer Science').exists())

