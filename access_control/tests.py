from pathlib import Path

from django.conf import settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import AccessLog


class AccessLogAPITests(APITestCase):
    def setUp(self):
        self.list_url = "/api/logs/"  # via router
        self.log_path = Path(settings.BASE_DIR) / "system_events.log"
        if self.log_path.exists():
            self.log_path.unlink()

    def test_create_log(self):
        payload = {
            "card_id": "C1001",
            "door_name": "Main Entrance",
            "access_granted": True,
        }
        resp = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertIn("id", resp.data)
        self.assertIn("timestamp", resp.data)
        self.assertTrue(self.log_path.exists())
        content = self.log_path.read_text(encoding="utf-8")
        self.assertIn("CREATE: Access log created for card C1001", content)
        self.assertIn("Status: GRANTED", content)

    def test_list_and_detail(self):
        log = AccessLog.objects.create(
            card_id="C1002", door_name="Back Door", access_granted=False
        )
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)

        detail_url = f"/api/logs/{log.pk}/"
        resp = self.client.get(detail_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["card_id"], "C1002")

    def test_update_does_not_change_timestamp(self):
        log = AccessLog.objects.create(
            card_id="C1003", door_name="Side Door", access_granted=True
        )
        old_ts = log.timestamp
        detail_url = f"/api/logs/{log.pk}/"

        payload = {
            "card_id": "C1003",
            "door_name": "Side Door",
            "access_granted": False,
            "timestamp": "2000-01-01T00:00:00Z",  # should be ignored
        }
        resp = self.client.put(detail_url, payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

        log.refresh_from_db()
        self.assertEqual(log.access_granted, False)
        self.assertEqual(log.timestamp, old_ts)

    def test_delete_log_returns_204_and_writes_event(self):
        log = AccessLog.objects.create(
            card_id="C1004", door_name="Garage", access_granted=True
        )
        detail_url = f"/api/logs/{log.pk}/"
        resp = self.client.delete(detail_url)
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(AccessLog.objects.filter(pk=log.pk).exists())

        # signal should have written a DELETE entry
        self.assertTrue(self.log_path.exists())
        content = self.log_path.read_text(encoding="utf-8")
        self.assertIn("DELETE: Access log (ID:", content)
        self.assertIn("for card C1004", content)

    def test_filter_by_card_id(self):
        AccessLog.objects.create(card_id="C1005", door_name="D1", access_granted=True)
        AccessLog.objects.create(card_id="C1006", door_name="D2", access_granted=False)

        resp = self.client.get(self.list_url + "?card_id=C1005")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["card_id"], "C1005")

    def test_filter_by_id(self):
        log1 = AccessLog.objects.create(
            card_id="C2001", door_name="D1", access_granted=True
        )
        AccessLog.objects.create(card_id="C2002", door_name="D2", access_granted=False)

        resp = self.client.get(self.list_url + f"?id={log1.pk}")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["id"], log1.pk)
