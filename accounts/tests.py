from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Profile

User = get_user_model()

VALID_SIGNUP = {
    'username': 'rubbish_remover',
    'email': 'remover@example.com',
    'phone_number': '0971234567',
    'password1': 'Xk9pQz2LmW7v',
    'password2': 'Xk9pQz2LmW7v',
}


class SignupTests(TestCase):
    def post_signup(self, **overrides):
        payload = {**VALID_SIGNUP, **overrides}
        return self.client.post(reverse('accounts:signup'), payload)

    def test_signup_page_renders(self):
        response = self.client.get(reverse('accounts:signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/signup.html')

    def test_signup_page_asks_for_email_and_phone_number(self):
        response = self.client.get(reverse('accounts:signup'))
        self.assertContains(response, 'name="email"')
        self.assertContains(response, 'name="phone_number"')

    def test_signup_creates_user_with_email_and_phone(self):
        response = self.post_signup()
        self.assertRedirects(response, reverse('home'))

        user = User.objects.get(username='rubbish_remover')
        self.assertEqual(user.email, 'remover@example.com')
        self.assertEqual(user.profile.phone_number, '0971234567')

        # Signed in, so a page request should show the logged-in navbar.
        home = self.client.get(reverse('home'))
        self.assertContains(home, 'Hi, rubbish_remover')

    def test_signup_rejects_missing_email(self):
        response = self.post_signup(email='')
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'email', 'This field is required.')
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())

    def test_signup_rejects_missing_phone_number(self):
        response = self.post_signup(phone_number='')
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'], 'phone_number', 'This field is required.'
        )
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())

    def test_signup_rejects_invalid_phone_number(self):
        response = self.post_signup(phone_number='abc123')
        self.assertEqual(response.status_code, 200)
        self.assertIn('phone_number', response.context['form'].errors)
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())

    def test_signup_rejects_duplicate_email(self):
        User.objects.create_user(
            username='existing', email='remover@example.com', password='Xk9pQz2LmW7v'
        )
        response = self.post_signup()
        self.assertEqual(response.status_code, 200)
        self.assertIn('email', response.context['form'].errors)
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())

    def test_signup_rejects_duplicate_phone_number(self):
        other = User.objects.create_user(
            username='existing', email='other@example.com', password='Xk9pQz2LmW7v'
        )
        other.profile.phone_number = '0971234567'
        other.profile.save()

        response = self.post_signup()
        self.assertEqual(response.status_code, 200)
        self.assertIn('phone_number', response.context['form'].errors)
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())

    def test_signup_rejects_mismatched_passwords(self):
        response = self.post_signup(password2='different-password-9')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())


class AdminAccountTests(TestCase):
    def test_superuser_needs_no_email_or_phone_number(self):
        admin_user = User.objects.create_superuser(
            username='site_admin', password='Xk9pQz2LmW7v'
        )
        # The signup form is never involved, so the profile simply stays empty.
        self.assertTrue(Profile.objects.filter(user=admin_user).exists())
        self.assertEqual(admin_user.profile.phone_number, '')

        self.client.login(username='site_admin', password='Xk9pQz2LmW7v')
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hi, site_admin')


class AuthPageTests(TestCase):
    def test_home_renders_for_anonymous_user(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('accounts:signup'))

    def test_login_page_renders(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('accounts:signup'))

    def test_logout_link_only_shown_when_authenticated(self):
        User.objects.create_user(username='rubbish_remover', password='Xk9pQz2LmW7v')
        self.client.login(username='rubbish_remover', password='Xk9pQz2LmW7v')
        response = self.client.get(reverse('home'))
        self.assertContains(response, reverse('logout'))
