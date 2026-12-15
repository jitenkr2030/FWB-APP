"""Template context processors shared across INTIMLY views."""
from django.conf import settings


def platform_context(request):
    """Expose product-wide constants and the authenticated member's status."""
    user = getattr(request, "user", None)
    ctx = {
        "PLATFORM_NAME": "INTIMLY",
        "PLATFORM_TAGLINE": "Friends with Benefits — chemistry, consent & discretion.",
        "RELATIONSHIP_CATEGORY": settings.INTIMLY_RELATIONSHIP_CATEGORY,
        "MIN_AGE": settings.INTIMLY_MIN_AGE,
        "MARKET_COUNTRY": settings.INTIMLY_MARKET_COUNTRY,
        "PLANS": settings.INTIMLY_PLANS,
    }
    if user and user.is_authenticated:
        ctx.update({
            "has_unrestricted_access": getattr(user, "has_unrestricted_access", False),
            "verification_level": getattr(user, "verification_level", "none"),
            "is_age_assured": getattr(user, "is_age_assured", False),
        })
    return ctx
