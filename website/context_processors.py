from django.db.models import Q

from .models import Message


def header_counts(request):
    """Unread badges and recent chat partners shown on every page."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {}

    partners, seen = [], set()
    recent = (Message.objects.filter(Q(sender=user) | Q(recipient=user))
              .select_related("sender__profile", "recipient__profile").order_by("-created_at")[:40])
    for m in recent:
        other = m.recipient if m.sender_id == user.pk else m.sender
        if other.pk not in seen:
            seen.add(other.pk)
            partners.append(other)
        if len(partners) == 3:
            break

    return {
        "unread_notifications": user.notifications.filter(is_read=False).count(),
        "unread_messages": Message.objects.filter(recipient=user, is_read=False).count(),
        "dm_partners": partners,
    }
