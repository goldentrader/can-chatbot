from django.test import TestCase, Client
from django.urls import reverse
from chatbot.models import Team, Match, Conversation, Message, RAGDocument
from datetime import datetime, timedelta
import json


class TeamViewSetTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()
        self.team1 = Team.objects.create(name="Morocco", country_code="MAR")
        self.team2 = Team.objects.create(name="Egypt", country_code="EGY")

    def test_list_teams(self) -> None:
        response = self.client.get(reverse("team-list"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)

    def test_filter_teams_by_name(self) -> None:
        response = self.client.get(reverse("team-list"), {"name": "Morocco"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "Morocco")


class MatchViewSetTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()
        self.home_team = Team.objects.create(name="Morocco", country_code="MAR")
        self.away_team = Team.objects.create(name="Egypt", country_code="EGY")
        self.match = Match.objects.create(
            date=datetime.now() + timedelta(days=5),
            home_team=self.home_team,
            away_team=self.away_team,
            group="A",
        )

    def test_list_matches(self) -> None:
        response = self.client.get(reverse("match-list"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 1)

    def test_standings_endpoint(self) -> None:
        response = self.client.get(reverse("match-standings"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("A", data)


class ChatViewTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()
        self.team = Team.objects.create(name="Morocco", country_code="MAR")
        self.doc = RAGDocument.objects.create(title="CAN 2025 Rules", content="Morocco hosts CAN 2025")

    def test_chat_endpoint_requires_query(self) -> None:
        response = self.client.post(reverse("chat"), data={}, content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_chat_endpoint_with_query(self) -> None:
        payload = {"query": "Tell me about CAN 2025", "language": "en"}
        response = self.client.post(reverse("chat"), data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("conversation_id", data)
        self.assertIn("response", data)
        self.assertIn("confidence", data)
        self.assertIn("sources", data)


class HealthCheckTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()

    def test_health_endpoint(self) -> None:
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "ok")
