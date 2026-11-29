import re

from django import template
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape, format_html
from django.utils.safestring import mark_safe

register = template.Library()

# Simple outline icons (original SVG paths, 24x24 viewBox).
ICONS = {
    "home": '<path d="M3 10.5 12 3l9 7.5V21h-6v-6H9v6H3z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "explore": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "messages": '<path d="M21 3 3 10l7 3 3 7z"/><path d="m10 13 11-10"/>',
    "create": '<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M12 8v8M8 12h8"/>',
    "heart": '<path d="M12 20s-7.5-4.6-9-9.3C2 7.4 4.2 4.5 7.3 4.5c2 0 3.6 1.1 4.7 2.7 1.1-1.6 2.7-2.7 4.7-2.7 3.1 0 5.3 2.9 4.3 6.2C19.5 15.4 12 20 12 20z"/>',
    "comment": '<path d="M20.5 11.5a8.5 8.5 0 0 1-12.6 7.4L3.5 20l1.2-4.3A8.5 8.5 0 1 1 20.5 11.5z"/>',
    "share": '<path d="M21 3 3 10l7 3 3 7z"/><path d="m10 13 11-10"/>',
    "save": '<path d="M6 3h12v18l-6-5-6 5z"/>',
    "grid": '<rect x="3" y="3" width="18" height="18"/><path d="M9 3v18M15 3v18M3 9h18M3 15h18"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4.5-6 8-6s7 2 8 6"/>',
    "tag": '<path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.2"/>',
    "more": '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
    "logout": '<path d="M15 4h4v16h-4"/><path d="M10 8l-4 4 4 4M6 12h10"/>',
    "camera": '<rect x="3" y="6" width="18" height="14" rx="3"/><circle cx="12" cy="13" r="4"/><path d="M8 6l1.5-2h5L16 6"/>',
    "close": '<path d="M5 5l14 14M19 5 5 19"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "location": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "back": '<path d="M15 5l-7 7 7 7"/>',
    "check": '<path d="m5 12 5 5 9-10"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "trend": '<path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "reels": '<rect x="3" y="3" width="18" height="18" rx="5"/><path d="m10 9 5 3-5 3z"/>',
    "moon": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    "chevron": '<path d="m9 6 6 6-6 6"/>',
    "chevron-left": '<path d="m15 6-6 6 6 6"/>',
    "login": '<path d="M9 4H5v16h4"/><path d="m14 8 4 4-4 4M18 12H8"/>',
}


@register.simple_tag
def icon(name, size=24, filled=False, cls=""):
    body = ICONS.get(name, "")
    fill = "currentColor" if filled else "none"
    return format_html(
        '<svg class="icon {}" width="{}" height="{}" viewBox="0 0 24 24" fill="{}" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>',
        cls, size, size, fill, mark_safe(body),
    )


@register.filter
def short_ago(value):
    """Instagram-style relative time: 'now', '5m', '3h', '2d', '4w', or a date."""
    if not value:
        return ""
    seconds = int((timezone.now() - value).total_seconds())
    if seconds < 60:
        return "now"
    for unit, size in (("m", 60), ("h", 3600), ("d", 86400), ("w", 604800)):
        nxt = {"m": 3600, "h": 86400, "d": 604800, "w": 604800 * 52}[unit]
        if seconds < nxt:
            return f"{seconds // size}{unit}"
    return value.strftime("%b %d, %Y")


TOKEN_RE = re.compile(r"(#\w+|@[\w.]+)")


@register.filter
def linkify(text):
    """Escape a caption/comment, then turn #hashtags and @mentions into links."""
    # Split the raw text first, then escape each piece — escaping first would turn
    # an apostrophe into "&#x27;" and the "#x27" would look like a hashtag.
    out = []
    for part in TOKEN_RE.split(text or ""):
        if part.startswith("#") and len(part) > 1:
            url = escape(reverse("explore") + "?tag=" + part[1:].lower())
            out.append(f'<a class="tag-link" href="{url}">{escape(part)}</a>')
        elif part.startswith("@") and len(part) > 1:
            username = part[1:].rstrip(".")
            url = escape(reverse("profile", args=[username]))
            out.append(f'<a class="tag-link" href="{url}">@{escape(username)}</a>{escape(part[1 + len(username):])}')
        else:
            out.append(escape(part))
    return mark_safe("".join(out))


@register.inclusion_tag("website/partials/avatar.html")
def avatar(user, size=32, ring=False):
    profile = getattr(user, "profile", None)
    initials = (profile.display_name if profile else user.username)[:1].upper()
    return {"u": user, "profile": profile, "size": size, "ring": ring, "initials": initials}


@register.filter
def compact(n):
    """1234 -> 1,234 ; 15300 -> 15.3K ; 2100000 -> 2.1M"""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return n
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}".rstrip("0").rstrip(".") + "K"
    return f"{n:,}"
