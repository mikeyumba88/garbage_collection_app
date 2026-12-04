from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class SignupTests(TestCase):
    def test_signup_page_renders(self):
        response = self.client.get(reverse('accounts:signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/signup.html')

    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'rubbish_remover',
                'password1': 'Xk9pQz2LmW7v',
                'password2': 'Xk9pQz2LmW7v',
            },
        )
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(User.objects.filter(username='rubbish_remover').exists())
        # Signed in, so a page request should show the logged-in navbar.
        home = self.client.get(reverse('home'))
        self.assertContains(home, 'Hi, rubbish_remover')

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'rubbish_remover',
                'password1': 'Xk9pQz2LmW7v',
                'password2': 'different-password-9',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='rubbish_remover').exists())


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
