#!/usr/bin/env python
"""
Management command to populate initial CAN 2025 data (teams, matches, documents).
Usage: python manage.py shell < load_sample_data.py
"""

from chatbot.models import Team, Match, RAGDocument, SentimentRecord
from datetime import datetime, timedelta
import random

# Clear existing data (optional)
# Team.objects.all().delete()
# Match.objects.all().delete()
# RAGDocument.objects.all().delete()

# Create teams
teams_data = [
    ("Morocco", "MAR"),
    ("Egypt", "EGY"),
    ("Senegal", "SEN"),
    ("Cameroon", "CMR"),
    ("Ghana", "GHA"),
    ("Nigeria", "NGA"),
    ("Ivory Coast", "CIV"),
    ("Mali", "MLI"),
    ("South Africa", "RSA"),
    ("Tunisia", "TUN"),
    ("Burundi", "BDI"),
    ("Uganda", "UGA"),
    ("Kenya", "KEN"),
    ("Zambia", "ZMB"),
    ("Zimbabwe", "ZWE"),
    ("Botswana", "BWA"),
]

teams = {}
for name, code in teams_data:
    team, _ = Team.objects.get_or_create(name=name, country_code=code)
    teams[name] = team
    print(f"✓ Team created: {name}")

# Create matches
groups = {"A": [teams["Morocco"], teams["Egypt"], teams["Senegal"], teams["Cameroon"]],
          "B": [teams["Ghana"], teams["Nigeria"], teams["Ivory Coast"], teams["Mali"]],
          "C": [teams["South Africa"], teams["Tunisia"], teams["Burundi"], teams["Uganda"]]}

base_date = datetime(2025, 1, 15, 20, 0)
match_id = 0

for group, group_teams in groups.items():
    for i, home in enumerate(group_teams):
        for away in group_teams[i+1:]:
            match_date = base_date + timedelta(days=match_id // 4)
            Match.objects.get_or_create(
                home_team=home,
                away_team=away,
                date=match_date,
                group=group,
                defaults={"home_score": None, "away_score": None}
            )
            print(f"✓ Match: {home.name} vs {away.name} on {group}")
            match_id += 1

# Create RAG documents
documents = [
    {
        "title": "CAN 2025 Tournament Overview",
        "content": "The Africa Cup of Nations 2025 is hosted by Morocco. It features 16 teams divided into 4 groups of 4 teams each.",
        "source": "https://www.caf.net/",
    },
    {
        "title": "Morocco National Team",
        "content": "Morocco is the host nation for CAN 2025. The team has a strong attacking lineup and is considered a favorite.",
        "source": "https://www.caf.net/",
    },
    {
        "title": "Senegal Football Team",
        "content": "Senegal is the defending champion. Led by their experienced coach, they aim to retain their title.",
        "source": "https://www.caf.net/",
    },
    {
        "title": "Egypt Qualification",
        "content": "Egypt qualified as one of the top teams in North Africa. They have a talented roster including Premier League players.",
        "source": "https://www.caf.net/",
    },
    {
        "title": "Tournament Groups",
        "content": "Group A: Morocco, Egypt, Senegal, Cameroon. Group B: Ghana, Nigeria, Ivory Coast, Mali. Group C: South Africa, Tunisia, Burundi, Uganda.",
        "source": "https://www.caf.net/",
    },
]

for doc_data in documents:
    RAGDocument.objects.get_or_create(
        title=doc_data["title"],
        defaults={
            "content": doc_data["content"],
            "source": doc_data["source"],
        }
    )
    print(f"✓ Document created: {doc_data['title']}")

# Create sentiment records
for team_name in list(teams.keys())[:8]:
    SentimentRecord.objects.create(
        team=teams[team_name],
        sentiment=random.uniform(-0.5, 1.0),
        source="twitter",
    )
    print(f"✓ Sentiment record for {team_name}")

print("\n✅ Sample data loaded successfully!")
