from unittest.mock import patch

from django.contrib.staticfiles import finders
from django.core import mail
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from .branding import ANDROID_ART, ANDROID_NAME
from .emailing import send_verification_email
from .models import AppNotification, LedgerEntry
from .services import post_wallet_entry
from .test_member_experience import MemberExperienceMixin

ANDROID = {"HTTP_USER_AGENT": "Mozilla/5.0 (Linux; Android 16; wv) LoungeRewardsAndroid/1"}
IOS = {"HTTP_USER_AGENT": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15"}


@override_settings(DEFAULT_BUSINESS_SLUG="shisha-bar", APP_NAME="Sams Club Lounge")
class RewardsTests(MemberExperienceMixin, TestCase):
    def setUp(self):
        self.create_experience()

    def test_android_login_registration_and_ios_remain_separate(self):
        for view in ("login", "register", "landing", "terms", "imprint", "privacy_policy", "account_deletion"):
            with self.subTest(view=view):
                page = self.client.get(reverse(view), **ANDROID)
                self.assertContains(page, ANDROID_NAME)
                self.assertContains(page, ANDROID_ART)
                self.assertNotContains(page, "SAMS CLUB<br>LOUNGE")
                self.assertNotContains(page, 'content:"SCL"')
                self.assertNotContains(page, "?v=scl-")
                apple = self.client.get(reverse(view), **IOS)
                self.assertContains(apple, "Sams Club Lounge")
                self.assertNotContains(apple, ANDROID_NAME)
                self.assertContains(apple, "/app-icon-192.png?v=scl-20260807-2")
        for ua in ("Android", "LoungeRewardsAndroid/1"):
            page = self.client.get(reverse("login"), HTTP_USER_AGENT=ua)
            self.assertContains(page, "Bei Lounge Rewards anmelden")
            self.assertNotContains(page, "Sams Club Lounge")
        self.assertContains(self.client.get(reverse("imprint"), **ANDROID), self.business.name)
        self.assertContains(self.client.get(reverse("landing"), **ANDROID), self.location_1.address.splitlines()[0])
        self.assertTrue(finders.find("android/play-icon.png"))

    def test_cache_identity_and_shortcuts(self):
        for endpoint in ("service_worker", "manifest"):
            android = self.client.get(reverse(endpoint), **ANDROID)
            self.assertIn("User-Agent", android["Vary"])
            self.assertContains(android, ANDROID_ART)
            self.assertNotContains(android, "scl-")
            old = self.client.get(reverse(endpoint), **IOS)
            self.assertContains(old, "scl-20260725")
            self.assertNotContains(old, ANDROID_ART)
        self.assertEqual(android.json()["name"], ANDROID_NAME)
        self.assertEqual(old.json()["name"], "Sams Club Lounge")
        for item in android.json()["shortcuts"]:
            self.assertEqual(item["icons"][0]["src"], ANDROID_ART)

    def test_login_wallet_receipt_and_notification_data(self):
        entry = post_wallet_entry(wallet=self.wallet, location=self.location_1, entry_type=LedgerEntry.Type.TOPUP,
                                  amount="45", actor=self.owner, description="Beleg 42")
        response = self.client.post(reverse("login"), {"username": self.customer.username, "password": "test"}, **ANDROID)
        self.assertEqual(response.status_code, 302)
        self.select_customer_location()
        dashboard = self.client.get(reverse("customer_dashboard"), **ANDROID)
        for text in ("LOUNGE<br>REWARDS", "wallet-payment-qr", "45,00", self.wallet.member_number):
            self.assertContains(dashboard, text)
        self.assertNotContains(dashboard, "SAMS CLUB<br>LOUNGE")
        receipt = self.client.get(reverse("bill_detail", args=[entry.pk]), **ANDROID)
        self.assertContains(receipt, "LOUNGE REWARDS")
        self.assertContains(receipt, "Beleg 42")
        self.assertContains(receipt, self.location_1.name)
        notice = AppNotification.objects.create(recipient=self.customer, business=self.business, title="SAMS Nachricht",
                                                 body=f"Zahlung bei {self.location_1.name}")
        for endpoint in ("notification_center", "api_notifications"):
            self.assertContains(self.client.get(reverse(endpoint), **ANDROID), "Lounge Rewards")
            self.assertContains(self.client.get(reverse(endpoint), **IOS), "SAMS Nachricht")
        notice.refresh_from_db()
        self.assertEqual(notice.title, "SAMS Nachricht")
        self.assertContains(self.client.get(reverse("customer_dashboard"), **IOS), "SAMS CLUB<br>LOUNGE")

    def test_request_scoped_verification_email(self):
        for client, expected in ((ANDROID, ANDROID_NAME), (IOS, "Sams Club Lounge")):
            request = RequestFactory().get(reverse("register"), **client)
            send_verification_email(request, self.customer)
            self.assertIn(expected, mail.outbox[-1].subject)
            self.assertIn(expected, mail.outbox[-1].body)
            self.assertIn(self.business.name, mail.outbox[-1].alternatives[0].content)

    @patch("cards.push_services._firebase_app")
    @patch("firebase_admin.messaging.send_each_for_multicast")
    def test_fcm_keeps_existing_channel_and_merchant_data(self, send, firebase):
        from types import SimpleNamespace
        from .push_services import _send_android
        notification = AppNotification.objects.create(recipient=self.customer, business=self.business,
            title="SAMS Mitteilungen", body=f"Zahlung bei {self.location_1.name}")
        send.return_value = SimpleNamespace(responses=[SimpleNamespace(success=True)], success_count=1)
        _send_android(notification, [SimpleNamespace(token="synthetic")])
        payload = send.call_args.args[0]
        self.assertEqual(payload.notification.title, "Lounge Rewards · Mitteilungen")
        self.assertEqual(payload.notification.body, notification.body)
        self.assertEqual(payload.android.notification.channel_id, "sams_updates")
        self.assertEqual(notification.title, "SAMS Mitteilungen")
