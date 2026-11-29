import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Follow, Post

TINY_GIF = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x00\x00\x00\x00\x00"
    b",\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)
MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class SnapgramTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        self.alice = User.objects.create_user("alice", "alice@example.com", "S3cure-pass!")
        self.bob = User.objects.create_user("bob", "bob@example.com", "S3cure-pass!")
        self.post = Post.objects.create(
            author=self.bob, caption="Hello #sunset", image=SimpleUploadedFile("a.gif", TINY_GIF, "image/gif")
        )

    def test_public_pages_load(self):
        for url in [
            reverse("home"), reverse("explore"), reverse("post_detail", args=[self.post.pk]),
            reverse("profile", args=["bob"]), reverse("login"), reverse("signup"),
            reverse("about"), reverse("help"), reverse("privacy"),
            reverse("followers", args=["bob"]), f"{reverse('explore')}?tag=sunset",
        ]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_signup_hashes_password_and_logs_in(self):
        resp = self.client.post(reverse("signup"), {
            "email": "new@example.com", "full_name": "New User", "username": "new.user",
            "password1": "Tricky-pass-99", "password2": "Tricky-pass-99",
        })
        self.assertRedirects(resp, reverse("home"))
        user = User.objects.get(username="new.user")
        self.assertNotEqual(user.password, "Tricky-pass-99")
        self.assertTrue(user.check_password("Tricky-pass-99"))
        self.assertEqual(user.profile.full_name, "New User")

    def test_signup_rejects_mismatched_passwords_and_empty_fields(self):
        resp = self.client.post(reverse("signup"), {
            "email": "x@example.com", "full_name": "X", "username": "xuser",
            "password1": "Tricky-pass-99", "password2": "different-99",
        })
        self.assertContains(resp, "Passwords do not match.")
        resp = self.client.post(reverse("signup"), {})
        self.assertContains(resp, "This field is required.")
        self.assertFalse(User.objects.filter(username="xuser").exists())

    def test_login_with_username_or_email(self):
        resp = self.client.post(reverse("login"), {"login": "alice@example.com", "password": "S3cure-pass!"})
        self.assertRedirects(resp, reverse("home"))
        self.client.post(reverse("logout"))
        resp = self.client.post(reverse("login"), {"login": "alice", "password": "wrong"})
        self.assertContains(resp, "password was incorrect")

    def test_like_follow_comment_flow(self):
        self.client.login(username="alice", password="S3cure-pass!")
        self.client.post(reverse("post_like", args=[self.post.pk]))
        self.assertTrue(self.post.likes.filter(pk=self.alice.pk).exists())
        self.client.post(reverse("follow_toggle", args=["bob"]))
        self.assertTrue(Follow.objects.filter(follower=self.alice, following=self.bob).exists())
        self.client.post(reverse("post_detail", args=[self.post.pk]), {"text": "Nice!"})
        self.assertEqual(self.post.comments.count(), 1)
        self.assertEqual(self.bob.notifications.count(), 3)
        feed = self.client.get(reverse("home"))
        self.assertContains(feed, "Hello")

    def test_linkify_escapes_without_fake_hashtags(self):
        from .templatetags.snap_tags import linkify
        html = linkify("Who's <b>here</b> #fun @bob")
        self.assertIn("Who&#x27;s &lt;b&gt;here&lt;/b&gt;", html)
        self.assertIn('href="/explore/?tag=fun"', html)
        self.assertIn('href="/bob/"', html)
        self.assertNotIn("tag=x27", html)

    def test_create_post_requires_login(self):
        resp = self.client.get(reverse("post_create"))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('post_create')}")

    def test_direct_message(self):
        self.client.login(username="alice", password="S3cure-pass!")
        self.client.post(reverse("thread", args=["bob"]), {"text": "Hi Bob"})
        self.client.logout()
        self.client.login(username="bob", password="S3cure-pass!")
        resp = self.client.get(reverse("thread", args=["alice"]))
        self.assertContains(resp, "Hi Bob")
