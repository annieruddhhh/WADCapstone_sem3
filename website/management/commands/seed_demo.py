"""
Load demo users, posts, comments, follows, stories and messages.

Post and story photos come from website/demo_photos/seed/ (free Pexels licence,
credits in demo_photos/seed_photos.tsv and README.md). Avatars are drawn with
Pillow. If a photo file is missing, a generated picture is used instead.

    python manage.py seed_demo           # create demo data (or refresh stories)
    python manage.py seed_demo --reset   # wipe demo users and recreate everything
"""

import io
import math
import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from website.models import Comment, Follow, Message, Notification, Post, Story

DEMO_PASSWORD = "snapdemo123"

PHOTO_DIR = Path(__file__).resolve().parents[2] / "demo_photos" / "seed"


def real_photo(key):
    """Load a real photo (EXIF-rotated, metadata dropped) or return None."""
    path = PHOTO_DIR / f"{key}.jpg"
    if not path.exists():
        return None
    with Image.open(path) as img:
        return ImageOps.exif_transpose(img).convert("RGB")

PALETTES = [
    ((255, 154, 60), (255, 61, 119)),
    ((32, 64, 150), (120, 200, 255)),
    ((20, 120, 90), (180, 240, 160)),
    ((90, 40, 160), (255, 120, 200)),
    ((250, 210, 90), (240, 90, 60)),
    ((10, 30, 60), (60, 120, 170)),
    ((240, 180, 200), (130, 160, 255)),
    ((40, 40, 40), (200, 120, 60)),
]

USERS = [
    ("aarav.travels", "Aarav Sharma", "Backpacker 🎒 | 23 countries | Chasing sunsets", True),
    ("priya.eats", "Priya Nair", "Food blogger 🍜 Mumbai | Recipes & cafe reviews", True),
    ("rohan.clicks", "Rohan Verma", "Street & landscape photographer 📷", False),
    ("meera.art", "Meera Iyer", "Digital artist 🎨 | Commissions open", False),
    ("kabir.fit", "Kabir Singh", "Fitness coach 💪 | Morning runs & mountains", False),
    ("ananya.codes", "Ananya Gupta", "CS student 👩‍💻 | Django & coffee", False),
    ("ishaan.music", "Ishaan Mehta", "Guitarist 🎸 | Weekend gigs in Pune", False),
    ("zoya.style", "Zoya Khan", "Fashion & lifestyle ✨", True),
]

POSTS = {
    "aarav.travels": [
        ("sunset", "Golden hour hits different in the mountains 🌄 #travel #sunset #mountains", "Manali, India"),
        ("ocean", "Salt in the air, sand in my hair 🌊 #beach #travel #wanderlust", "Gokarna, Karnataka"),
        ("night", "Stars over the desert camp ✨ #nightsky #travel", "Jaisalmer, Rajasthan"),
    ],
    "priya.eats": [
        ("food", "Sunday brunch done right 🥞☕ #food #brunch #foodie", "Bandra, Mumbai"),
        ("food", "Homemade ramen night! Recipe in bio 🍜 #food #homecooking", ""),
        ("abstract", "Colour palette of my spice box 🌶️ #food #colors", ""),
    ],
    "rohan.clicks": [
        ("city", "City lights never sleep 🌃 #city #photography #night", "Mumbai"),
        ("mountains", "Layers of blue 🏔️ #mountains #photography #landscape", "Spiti Valley"),
        ("sunset", "Last light over the lake #photography #sunset", "Udaipur"),
    ],
    "meera.art": [
        ("abstract", "New piece: 'Echoes' 🎨 #art #digitalart #abstract", ""),
        ("circles", "Playing with circles and gradients #art #design", ""),
        ("abstract", "Commission for @zoya.style 💜 #art #digitalart", ""),
    ],
    "kabir.fit": [
        ("mountains", "5 AM summit run. Worth every step 🏃‍♂️ #fitness #mountains #motivation", "Kedarkantha"),
        ("ocean", "Beach workout session 🌊 #fitness #beach", "Goa"),
    ],
    "ananya.codes": [
        ("grid", "Shipped my first Django app today 🚀 #coding #django #python", "College lab"),
        ("night", "Late-night debugging with lo-fi beats 🌙 #coding #studentlife", ""),
    ],
    "ishaan.music": [
        ("circles", "Soundcheck vibes 🎸 #music #livemusic", "Pune"),
        ("city", "Gig tonight! Who's coming? 🎶 #music #weekend", "Koregaon Park, Pune"),
    ],
    "zoya.style": [
        ("abstract", "Monday mood board ✨ #fashion #style #colors", ""),
        ("sunset", "Sunset fits 🌅 #fashion #sunset", "Marine Drive"),
        ("circles", "Loving this art by @meera.art 💜 #art #style", ""),
    ],
}

COMMENTS = [
    "This is stunning 😍", "Wow, love the colours!", "Goals 🔥", "Need to visit this place!",
    "Amazing shot 👏", "So aesthetic ✨", "Take me with you next time!", "Beautiful 💙",
    "Recipe please 🙏", "Can't stop looking at this", "Absolutely love it!", "Vibes 🙌",
]

MESSAGES = [
    ("priya.eats", "aarav.travels", "Hey! Where was that mountain sunset shot?"),
    ("aarav.travels", "priya.eats", "Manali! Went there last month 😊"),
    ("priya.eats", "aarav.travels", "Adding it to my list. Any cafe recommendations there?"),
    ("aarav.travels", "priya.eats", "Café 1947 in Old Manali — you'll love it!"),
    ("meera.art", "zoya.style", "Hope you liked the commission 💜"),
    ("zoya.style", "meera.art", "Loved it!! Posted it already ✨"),
]


# ---------------------------------------------------------------------------
# Image generation
# ---------------------------------------------------------------------------

def gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGB", size, top)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=color)
    return img


def make_scene(kind, rng, size=(1080, 1080)):
    w, h = size
    top, bottom = rng.choice(PALETTES)
    img = gradient(size, top, bottom)
    draw = ImageDraw.Draw(img, "RGBA")

    if kind in ("sunset", "mountains"):
        sun_y = h * (0.45 if kind == "sunset" else 0.3)
        r = w * 0.16
        draw.ellipse([w * 0.5 - r, sun_y - r, w * 0.5 + r, sun_y + r], fill=(255, 240, 200, 230))
        for layer in range(4):
            base = h * (0.55 + layer * 0.1)
            shade = 30 + layer * 25
            pts = [(0, h)]
            for x in range(0, w + 60, 60):
                pts.append((x, base - rng.randint(0, int(h * 0.18)) + layer * 10))
            pts.append((w, h))
            draw.polygon(pts, fill=(shade, shade // 2 + 20, shade + 40, 235))
    elif kind == "ocean":
        r = w * 0.1
        draw.ellipse([w * 0.7 - r, h * 0.2 - r, w * 0.7 + r, h * 0.2 + r], fill=(255, 250, 220, 220))
        for i in range(9):
            y0 = h * 0.5 + i * h * 0.06
            pts = [(x, y0 + math.sin(x / 70 + i) * 14) for x in range(0, w + 20, 20)]
            pts += [(w, h), (0, h)]
            draw.polygon(pts, fill=(20 + i * 8, 90 + i * 12, 160 + i * 8, 120))
        draw.rectangle([0, h * 0.85, w, h], fill=(240, 220, 170, 255))
    elif kind == "city":
        draw.rectangle([0, 0, w, h], fill=(10, 10, 40, 120))
        x = 0
        while x < w:
            bw = rng.randint(70, 160)
            bh = rng.randint(int(h * 0.25), int(h * 0.75))
            draw.rectangle([x, h - bh, x + bw, h], fill=(20, 20, 35, 255))
            for wy in range(h - bh + 20, h - 20, 34):
                for wx in range(x + 12, x + bw - 16, 26):
                    if rng.random() > 0.45:
                        draw.rectangle([wx, wy, wx + 12, wy + 16], fill=(255, 210, 120, 230))
            x += bw + rng.randint(4, 14)
    elif kind == "night":
        draw.rectangle([0, 0, w, h], fill=(5, 5, 30, 170))
        for _ in range(260):
            sx, sy, sr = rng.randint(0, w), rng.randint(0, int(h * 0.75)), rng.choice([1, 1, 2, 3])
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, rng.randint(120, 255)))
        draw.ellipse([w * 0.7, h * 0.12, w * 0.84, h * 0.26], fill=(250, 245, 220, 255))
        pts = [(0, h)] + [(x, h * 0.8 - rng.randint(0, 80)) for x in range(0, w + 90, 90)] + [(w, h)]
        draw.polygon(pts, fill=(0, 0, 10, 255))
    elif kind == "food":
        draw.rectangle([0, 0, w, h], fill=(120, 80, 50, 120))
        cx, cy = w / 2, h / 2
        draw.ellipse([cx - 400, cy - 400, cx + 400, cy + 400], fill=(250, 250, 245, 255))
        draw.ellipse([cx - 320, cy - 320, cx + 320, cy + 320], fill=(240, 236, 228, 255))
        for _ in range(14):
            a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0, 220)
            px, py, pr = cx + math.cos(a) * d, cy + math.sin(a) * d, rng.randint(40, 90)
            col = rng.choice([(230, 90, 60), (250, 190, 60), (90, 170, 80), (200, 60, 90), (245, 225, 170)])
            draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col + (235,))
    elif kind == "circles":
        for _ in range(16):
            r = rng.randint(60, 260)
            cx, cy = rng.randint(0, w), rng.randint(0, h)
            col = tuple(rng.randint(60, 255) for _ in range(3)) + (rng.randint(90, 170),)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    elif kind == "grid":
        draw.rectangle([0, 0, w, h], fill=(15, 20, 35, 200))
        for y in range(120, h - 100, 54):
            x = 100 + rng.randint(0, 3) * 40
            for _ in range(rng.randint(2, 5)):
                seg = rng.randint(60, 220)
                col = rng.choice([(120, 200, 255), (255, 140, 180), (160, 240, 160), (255, 210, 120)])
                draw.rounded_rectangle([x, y, x + seg, y + 22], radius=10, fill=col + (230,))
                x += seg + 24
    else:  # abstract
        for _ in range(7):
            pts = [(rng.randint(-100, w + 100), rng.randint(-100, h + 100)) for _ in range(3)]
            col = tuple(rng.randint(40, 255) for _ in range(3)) + (rng.randint(100, 180),)
            draw.polygon(pts, fill=col)
        img = img.filter(ImageFilter.GaussianBlur(2))

    return img


def make_avatar(initial, rng, size=320):
    top, bottom = rng.choice(PALETTES)
    img = gradient((size, size), top, bottom)
    draw = ImageDraw.Draw(img, "RGBA")
    draw.ellipse([size * 0.3, size * 0.16, size * 0.7, size * 0.56], fill=(255, 255, 255, 210))
    draw.ellipse([size * 0.12, size * 0.62, size * 0.88, size * 1.3], fill=(255, 255, 255, 210))
    return img


def to_file(img, name, fmt="JPEG"):
    buf = io.BytesIO()
    img.save(buf, fmt, quality=86)
    return ContentFile(buf.getvalue(), name=name)


# ---------------------------------------------------------------------------
# Command
# ---------------------------------------------------------------------------

class Command(BaseCommand):
    help = "Create demo users, posts, comments, likes, follows, stories and messages."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete demo users first and recreate everything.")

    def handle(self, *args, reset=False, **options):
        rng = random.Random(42)
        usernames = [u[0] for u in USERS]

        if reset:
            User.objects.filter(username__in=usernames).delete()
            self.stdout.write("Removed existing demo users.")

        if User.objects.filter(username__in=usernames).exists():
            self.refresh_stories(rng, usernames)
            self.stdout.write(self.style.SUCCESS("Demo data already exists — stories refreshed for the next 24 hours."))
            return

        now = timezone.now()
        users = {}
        for username, full_name, bio, verified in USERS:
            user = User.objects.create_user(username=username, email=f"{username}@example.com", password=DEMO_PASSWORD)
            p = user.profile
            p.full_name, p.bio, p.is_verified = full_name, bio, verified
            p.avatar.save(f"{username}.jpg", to_file(make_avatar(full_name[0], rng), f"{username}.jpg"), save=False)
            p.save()
            users[username] = user

        # Follow graph: everyone follows a random subset of others.
        for user in users.values():
            for other in rng.sample(list(users.values()), k=rng.randint(3, 6)):
                if other != user:
                    Follow.objects.get_or_create(follower=user, following=other)

        # Posts with likes and comments.
        all_users = list(users.values())
        for username, items in POSTS.items():
            for i, (kind, caption, location) in enumerate(items):
                created = now - timedelta(hours=rng.randint(1, 24 * 20))
                post = Post(author=users[username], caption=caption, location=location, created_at=created)
                photo = real_photo(f"{username.split('.')[0]}_{i}") or make_scene(kind, rng)
                post.image.save(f"{username}_{i}.jpg", to_file(photo, f"{username}_{i}.jpg"), save=False)
                post.save()
                likers = rng.sample(all_users, k=rng.randint(2, len(all_users)))
                post.likes.add(*likers)
                for _ in range(rng.randint(1, 4)):
                    author = rng.choice(all_users)
                    Comment.objects.create(
                        post=post, author=author, text=rng.choice(COMMENTS),
                        created_at=created + timedelta(minutes=rng.randint(5, 600)),
                    )
                    Notification.notify(recipient=post.author, actor=author, verb=Notification.COMMENT, post=post)

        for i, (sender, recipient, text) in enumerate(MESSAGES):
            Message.objects.create(
                sender=users[sender], recipient=users[recipient], text=text,
                created_at=now - timedelta(hours=5) + timedelta(minutes=i * 7), is_read=True,
            )

        self.refresh_stories(rng, usernames)
        self.stdout.write(self.style.SUCCESS(
            f"Created {len(users)} demo users, {Post.objects.count()} posts. "
            f"Log in as any of them (e.g. 'ananya.codes') with password '{DEMO_PASSWORD}'."
        ))

    def refresh_stories(self, rng, usernames):
        """Stories expire after 24h, so (re)create a fresh set for a few users."""
        Story.objects.filter(author__username__in=usernames).delete()
        now = timezone.now()
        story_keys = sorted(PHOTO_DIR.glob("story_*.jpg")) if PHOTO_DIR.exists() else []
        n = 0
        for username in usernames[:6]:
            user = User.objects.get(username=username)
            for j in range(rng.randint(1, 3)):
                kind = rng.choice(["sunset", "ocean", "city", "night", "circles", "abstract"])
                story = Story(author=user, created_at=now - timedelta(minutes=rng.randint(5, 600)))
                name = f"story_{username}_{j}.jpg"
                photo = None
                if story_keys:
                    photo = real_photo(story_keys[n % len(story_keys)].stem)
                    n += 1
                photo = photo or make_scene(kind, rng, size=(720, 1280))
                story.image.save(name, to_file(photo, name), save=False)
                story.save()
