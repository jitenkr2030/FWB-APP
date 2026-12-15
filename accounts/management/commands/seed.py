"""
Seed INTIMLY with demonstrable demo data.

Run:  python manage.py seed

Creates one superuser, ~12 verified-adult members with profiles, FWB
preferences, boundaries, prompt answers; a handful of mutual likes → matches →
conversations → messages; notifications, reports, moderation cases,
transactions, help articles, safety resources and legal documents.

Idempotent: safe to run repeatedly (uses get_or_create / update_or_create).
"""
import io
import random
from datetime import date, timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image

from accounts.models import (
    Profile, ProfilePhoto, ProfilePrompt, ProfilePromptAnswer, User, VerificationRecord,
)
from ai_engine.models import CompatibilityScore, FraudSignal, ModerationFlag
from billing.models import MemberSubscription, Transaction
from discovery.models import Like, Match, DiscoveryImpression
from messaging.models import Conversation, Message, CallInvitation
from notifications.models import Notification, NotificationPreference
from preferences.models import Boundary, ExpectationAnswer, FWBPreference
from safety.models import Block, ModerationCase, Report
from support.models import HelpArticle, LegalDocument, SafetyResource
from adminpanel.models import AdminProfile


NAMES = [
    ("Aarav", "Man", "he/him", "Straight", "Mumbai", "fitness, coffee, techno, travel"),
    ("Diya", "Woman", "she/her", "Straight", "Bengaluru", "yoga, reading, jazz, painting"),
    ("Ishaan", "Man", "he/him", "Bisexual", "Delhi", "gaming, cooking, films, hiking"),
    ("Meera", "Woman", "she/her", "Bisexual", "Pune", "photography, cycling, wine, dogs"),
    ("Kabir", "Non-binary", "they/them", "Queer", "Hyderabad", "music, books, climbing, tea"),
    ("Ananya", "Woman", "she/her", "Pansexual", "Chennai", "dance, baking, podcasts, cats"),
    ("Rohan", "Man", "he/him", "Straight", "Kolkata", "cricket, whisky, sci-fi, gym"),
    ("Sara", "Woman", "she/her", "Bisexual", "Goa", "surfing, sunsets, indie, vegan"),
    ("Vikram", "Man", "he/him", "Queer", "Jaipur", "architecture, history, espresso, runs"),
    ("Naina", "Non-binary", "they/them", "Pansexual", "Chandigarh", "pottery, plants, ambient, books"),
    ("Arjun", "Man", "he/him", "Straight", "Ahmedabad", "tech, basketball, anime, ramen"),
    ("Zara", "Woman", "she/her", "Bisexual", "Lucknow", "poetry, theatre, wine, travel"),
]

INTERESTS_POOL = ["fitness", "coffee", "travel", "reading", "music", "cooking", "films",
                  "yoga", "photography", "gaming", "hiking", "dance", "dogs", "cats", "wine",
                  "cricket", "surfing", "books", "art", "tech"]

LANGS = ["English", "Hindi", "Tamil", "Telugu", "Bengali", "Marathi", "Kannada", "Malayalam"]

PROMPT_TEXTS = [
    "A perfect low-key evening together looks like…",
    "My idea of a great friendship-with-benefits is…",
    "Consent, to me, means…",
    "Something I'm genuinely curious about…",
    "The best way to start a conversation with me is…",
]

QUESTIONNAIRE = [
    "Friendship and regular communication",
    "Physical intimacy with mutual consent",
    "Casual, non-exclusive expectations",
    "Exclusivity expectations",
    "Privacy and discretion",
    "Frequency of communication",
    "Preferred pace of getting to know someone",
    "Expectations around meeting",
    "Boundaries around sharing personal information",
]

BOUNDARY_SAMPLES = [
    ("comfortable", "Meeting in public for the first few times"),
    ("unwanted", "Pressure to move faster than I'm comfortable with"),
    ("communication", "No unsolicited intimate images"),
    ("personal_space", "I need my own time and space respected"),
    ("public_meeting", "First meeting always in a busy public place"),
    ("media_sharing", "No photos shared without explicit permission"),
    ("consent_withdrawal", "Consent can be withdrawn at any time, no questions asked"),
]


def placeholder_image(label, color):
    """Premium gradient avatar with the member's initial (branded placeholder).

    Real members upload their own photographs; the seed uses designed gradient
    avatars so the demo discovery feed looks intentional rather than empty.
    """
    from PIL import ImageDraw, ImageFont

    small = (96, 120)
    base = Image.new("RGB", small, color=(12, 12, 18))
    px = base.load()
    c1 = color
    c2 = tuple(max(0, int(v * 0.38)) for v in color)
    for y in range(small[1]):
        for x in range(small[0]):
            t = (x / small[0]) * 0.55 + (y / small[1]) * 0.45
            px[x, y] = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
    img = base.resize((480, 600), Image.BILINEAR)

    # Bottom scrim so the name overlay the template renders stays legible.
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rectangle(
        [0, img.size[1] - 230, img.size[0], img.size[1]], fill=(0, 0, 0, 78))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 230)
    except Exception:
        font = ImageFont.load_default()
    initial = (label or "I").strip()[:1].upper()
    bbox = draw.textbbox((0, 0), initial, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((img.size[0] - tw) / 2 - bbox[0],
         (img.size[1] - th) / 2 - bbox[1] - 30),
        initial, fill=(255, 255, 255), font=font)
    return ContentFile(_bytes(img), name=f"{label}.png")


def _bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class Command(BaseCommand):
    help = "Seed INTIMLY with demonstrable demo data."

    def handle(self, *args, **options):
        random.seed(42)
        now = timezone.now()

        # --- Superuser / admin ---
        admin, created = User.objects.get_or_create(
            email="admin@intimly.test",
            defaults={"phone": "+919000000000", "date_of_birth": date(1990, 1, 1),
                      "is_age_assured": True, "is_staff": True, "is_superuser": True,
                      "verification_level": User.VerificationLevel.IDENTITY,
                      "referral_code": "ADMIN00001"},
        )
        if created:
            admin.set_password("adminpass123")
            admin.save()
            Profile.objects.create(user=admin, display_name="INTIMLY Admin",
                                   city="Mumbai", country="IN",
                                   languages="English, Hindi",
                                   interests="product, safety, analytics")
            AdminProfile.objects.get_or_create(user=admin, role="super_admin")
            self.stdout.write(self.style.SUCCESS("Created superuser admin@intimly.test / adminpass123"))

        # --- Prompts ---
        prompts = []
        for text in PROMPT_TEXTS:
            p, _ = ProfilePrompt.objects.get_or_create(text=text)
            prompts.append(p)

        # --- Members ---
        members = []
        for i, (name, gender, pronouns, orientation, city, interests) in enumerate(NAMES):
            email = f"{name.lower()}@intimly.test"
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"phone": f"+9198765{i:04d}", "date_of_birth": date(1995 + (i % 8), (i % 12) + 1, (i % 27) + 1),
                          "is_age_assured": True,
                          "verification_level": User.VerificationLevel.SELFIE,
                          "referral_code": f"{name.upper()[:6]}{i:02d}"},
            )
            if created:
                user.set_password("intimly123")
                user.save()
                VerificationRecord.objects.create(
                    user=user, verification_type="mobile", status="approved", reviewed_at=now)
                VerificationRecord.objects.create(
                    user=user, verification_type="selfie", status="approved", reviewed_at=now)
            profile, _ = Profile.objects.update_or_create(
                user=user,
                defaults={"display_name": name, "gender_identity": gender, "pronouns": pronouns,
                          "sexual_orientation": orientation, "city": city, "country": "IN",
                          "languages": ", ".join(random.sample(LANGS, k=random.randint(1, 3))),
                          "occupation": random.choice(["Designer", "Engineer", "Doctor", "Teacher", "Founder", "Artist", "Analyst"]),
                          "education": random.choice(["Bachelors", "Masters", "PhD", "Diploma"]),
                          "interests": interests, "lifestyle": random.choice(["Active", "Relaxed", "Social", "Introverted", "Balanced"]),
                          "about_me": f"I value honest communication, mutual chemistry and clear boundaries. Looking for a FWB dynamic built on respect and discretion.",
                          "lat": random.uniform(8.0, 28.0), "lng": random.uniform(72.0, 88.0)})
            # Public photo
            if not profile.photos.exists():
                color = random.choice([(224, 99, 138), (200, 155, 74), (76, 195, 138), (120, 130, 200)])
                ProfilePhoto.objects.create(profile=profile, image=placeholder_image(name.lower(), color),
                                            order=0, is_approved=True, is_verified=True)
            # FWB preferences
            prefs, _ = FWBPreference.objects.get_or_create(user=user)
            prefs.preferred_age_min = random.choice([21, 23, 25, 27])
            prefs.preferred_age_max = random.choice([40, 45, 50])
            prefs.preferred_genders = random.choice(["woman", "man", "woman,man", "non-binary,woman,man"])
            prefs.preferred_city = city
            prefs.max_distance_km = random.choice([25, 50, 75, 100])
            prefs.preferred_languages = "English, Hindi"
            prefs.shared_interests = interests
            prefs.lifestyle_match = profile.lifestyle
            prefs.communication_preference = random.choice(["daily", "few_times_week", "weekly", "on_demand"])
            prefs.meeting_preference = random.choice(["weekly", "biweekly", "monthly", "flexible"])
            prefs.availability = random.choice(["weeknights", "weekends", "flexible"])
            prefs.exclusivity_expectation = random.choice(["non_exclusive", "exclusive", "open"])
            prefs.privacy_expectation = random.choice(["discreet", "balanced", "open"])
            prefs.save()
            # Boundaries
            if not user.boundaries.exists():
                for kind, desc in random.sample(BOUNDARY_SAMPLES, k=4):
                    Boundary.objects.create(user=user, kind=kind, description=desc)
            # Expectation answers (a few)
            for q in random.sample(QUESTIONNAIRE, k=5):
                ExpectationAnswer.objects.update_or_create(
                    user=user, question=q,
                    defaults={"answer": random.choice(["Important to me", "Open to discussion", "Yes", "Prefer to talk first"])})
            # Prompt answer
            if not profile.prompt_answers.exists():
                ProfilePromptAnswer.objects.create(
                    profile=profile, prompt=random.choice(prompts),
                    answer="Honesty, laughter and mutual respect first — everything else flows from there.")
            # Subscription (a few paid)
            tier = random.choices(["FREE", "PLUS", "PREMIUM", "ELITE"], weights=[50, 20, 20, 10])[0]
            sub, _ = MemberSubscription.objects.update_or_create(
                user=user, defaults={"tier": tier, "status": "active",
                                     "monthly_amount": {"FREE": 0, "PLUS": 199, "PREMIUM": 399, "ELITE": 799}[tier],
                                     "auto_renew": tier != "FREE",
                                     "expires_at": now + timedelta(days=20)})
            # Notification prefs
            NotificationPreference.objects.get_or_create(user=user)
            members.append(user)

        self.stdout.write(self.style.SUCCESS(f"Seeded {len(members)} verified-adult members."))

        # --- Likes, mutual matches, conversations, messages ---
        match_count = 0
        for i in range(0, len(members) - 1, 2):
            a, b = members[i], members[i + 1]
            Like.objects.get_or_create(from_user=a, to_user=b)
            Like.objects.get_or_create(from_user=b, to_user=a)
            lo, hi = sorted([a.pk, b.pk])
            m, created = Match.objects.get_or_create(user_a_id=lo, user_b_id=hi, is_active=True)
            if created:
                match_count += 1
                conv = Conversation.objects.create(match=m)
                Message.objects.create(conversation=conv, sender=a, body="Hey! Loved your profile — your interests sound like a great match.")
                Message.objects.create(conversation=conv, sender=b, body="Thanks! Same here. Want to start with a coffee in the city?")
                Message.objects.create(conversation=conv, sender=a, body="Absolutely. Public place, no pressure — how's your weekend?")
                Notification.objects.create(user=a, category="match", title="New mutual match", body=f"You matched with {b.profile.display_name}.", link=f"/chat/{m.pk}/")
                Notification.objects.create(user=b, category="match", title="New mutual match", body=f"You matched with {a.profile.display_name}.", link=f"/chat/{m.pk}/")
                Notification.objects.create(user=b, category="message", title="New message", body=f"{a.profile.display_name} sent you a message.", link=f"/chat/{m.pk}/")
        # A few extra one-sided likes (no match)
        for _ in range(8):
            a, b = random.sample(members, 2)
            Like.objects.get_or_create(from_user=a, to_user=b)
        self.stdout.write(self.style.SUCCESS(f"Created {match_count} mutual matches with conversations."))

        # --- Discovery impressions (so daily counts are realistic) ---
        for viewer in members[:5]:
            for viewed in random.sample(members, k=5):
                if viewed != viewer:
                    DiscoveryImpression.objects.create(viewer=viewer, viewed=viewed)

        # --- Compatibility scores for matched pairs ---
        for m in Match.objects.filter(is_active=True):
            try:
                from ai_engine.services import compute_compatibility
                score, comps = compute_compatibility(m.user_a, m.user_b)
                lo, hi = sorted([m.user_a_id, m.user_b_id])
                CompatibilityScore.objects.update_or_create(
                    user_a_id=lo, user_b_id=hi, defaults={"score": score, **comps})
            except Exception:
                pass

        # --- Reports + moderation cases ---
        if members:
            rep = members[0]; target = members[1]
            r, _ = Report.objects.get_or_create(
                reporter=rep, reported_user=target, reason="scam",
                defaults={"target_type": "profile", "detail": "Asked to move off-platform for money.",
                          "risk_level": "high", "status": "review"})
            ModerationCase.objects.get_or_create(report=r, defaults={"evidence": "User asked to move off-platform for money."})

        # --- Fraud signals / moderation flags ---
        for u in random.sample(members, k=3):
            FraudSignal.objects.get_or_create(user=u, signal_type="spam_pattern",
                                              defaults={"risk_level": "low", "detail": "Repetitive messages flagged."})
        for u in random.sample(members, k=2):
            ModerationFlag.objects.get_or_create(user=u, flag_type="text",
                                                 defaults={"severity": "medium", "target_id": u.pk})

        # --- Blocks ---
        if len(members) >= 4:
            Block.objects.get_or_create(blocker=members[2], blocked=members[3])

        # --- Transactions ---
        for u in members:
            sub = getattr(u, "subscription", None)
            if sub and sub.is_paid and not Transaction.objects.filter(
                    user=u, txn_type="subscription", amount=sub.monthly_amount).exists():
                Transaction.objects.create(
                    user=u, txn_type="subscription", amount=sub.monthly_amount,
                    status="success", gateway_ref=f"DEMO-{u.pk}", created_at=now - timedelta(days=5))

        # --- Help articles ---
        articles = [
            ("Getting verified", "getting-verified", "Verification", "Mobile OTP, email link, selfie and liveness checks keep INTIMLY safe. Submit a selfie in Verification status to unlock discovery."),
            ("Setting boundaries", "boundaries", "Safety", "Boundaries help two adults align before matching. Consent is always freely given, specific and ongoing — a preference is never automatic consent."),
            ("How matching works", "matching", "Discovery", "A match is created only after mutual interest. No premium, boost or payment can force a match or override another person's decision."),
            ("Privacy controls", "privacy", "Privacy", "Incognito discovery, approximate location, hidden status and selective photo sharing. Exact GPS is never exposed."),
            ("Managing your subscription", "subscriptions", "Billing", "Upgrade or cancel anytime. Cancellation stops auto-renew; access continues until expiry."),
            ("Reporting and blocking", "reporting", "Safety", "Report a profile, message, photo or call. Reports go through risk classification then human review."),
        ]
        for title, slug, cat, body in articles:
            HelpArticle.objects.update_or_create(slug=slug, defaults={"title": title, "category": cat, "body": body})

        # --- Safety resources & legal docs ---
        SafetyResource.objects.get_or_create(
            title="India Women's Helpline 1091", defaults={
                "body": "24x7 toll-free helpline for women in distress across India.", "contact": "1091",
                "is_emergency": True, "country": "IN"})
        SafetyResource.objects.get_or_create(
            title="Consent & safety education", defaults={
                "body": "Consent is freely given, specific, reversible, informed, enthusiastic and communicated. You can withdraw consent at any time.", "country": "IN"})
        for kind, ver in [("terms", "1.0"), ("privacy", "1.0"), ("community", "1.0"), ("consent", "1.0")]:
            LegalDocument.objects.get_or_create(kind=kind, version=ver, defaults={
                "body": f"INTIMLY {kind} document v{ver}. India market. Strictly for adults 18+.",
                "effective_from": date(2026, 1, 1), "country": "IN", "language": "en"})

        # --- v2: country config (Module 17) + coupons (Module 11) ---
        from accounts.models import CountryConfig
        from billing.models import Coupon
        from growth.models import Promotion
        from adminpanel.models import CMSContent
        for code, name, cur, age, p2, pp, pe in [
            ("IN", "India", "INR", 18, 199, 399, 799),
            ("US", "United States", "USD", 18, 4, 8, 16),
            ("GB", "United Kingdom", "GBP", 18, 3, 6, 12),
        ]:
            CountryConfig.objects.update_or_create(code=code, defaults={
                "name": name, "currency": cur, "min_age": age,
                "price_plus": p2, "price_premium": pp, "price_elite": pe,
                "is_enabled": code == "IN", "default_language": "en"})
        Coupon.objects.update_or_create(code="WELCOME10", defaults={
            "discount_percent": 10, "max_uses": 1000, "uses": 12,
            "valid_from": date(2026, 1, 1), "valid_to": date(2026, 12, 31), "is_active": True})
        Coupon.objects.update_or_create(code="FWB25", defaults={
            "discount_percent": 25, "max_uses": 500, "uses": 3,
            "valid_from": date(2026, 1, 1), "valid_to": date(2026, 6, 30), "is_active": True})
        Promotion.objects.update_or_create(code="LAUNCH", defaults={
            "name": "Launch offer", "kind": "discount", "value": 20,
            "starts_at": date(2026, 1, 1), "ends_at": date(2026, 3, 31),
            "is_active": True, "country": "IN"})
        CMSContent.objects.update_or_create(kind="banner", title="Welcome to INTIMLY", defaults={
            "body": "Verified adults only. Consent is always freely given, specific and ongoing.",
            "is_active": True, "country": ""})

        self.stdout.write(self.style.SUCCESS("Seed complete."))
        self.stdout.write("Login as superuser: admin@intimly.test / adminpass123")
        self.stdout.write("Login as member e.g.: aarav@intimly.test / intimly123")
