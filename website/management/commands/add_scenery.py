"""
Post real car, hill and scenery photos (free Pexels licence) to a user's feed.

    python manage.py add_scenery                    # posts as ananya.codes
    python manage.py add_scenery --user your_name   # posts as any account

Running it again replaces the earlier scenery posts instead of duplicating them.
Photo credits are listed in README.md.
"""

import io
import random
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from PIL import Image, ImageOps

from website.models import Comment, Post

PHOTO_DIR = Path(__file__).resolve().parents[2] / "demo_photos"

# (file, caption, location, photographer) — all photos from pexels.com
PHOTOS = [
    ("car_mountain_highway.jpg", "Open highway, mountains on both sides 🚗⛰️ #car #roadtrip #mountains", "Manali–Leh Highway", "Guilherme Rossi"),
    ("hills_clouds.jpg", "Clouds rolling over the green hills ☁️💚 #hills #nature #scenery", "Munnar, Kerala", "Adrien Olichon"),
    ("scenery_rice_terraces.jpg", "Layers of green as far as the eye can see 🌾 #scenery #nature #travel", "Mu Cang Chai, Vietnam", "Quang Nguyen Vinh"),
    ("car_red_suv.jpg", "Red SUV, rocky hills, zero plans 🚙🔥 #car #hills #adventure", "Spiti Valley", "Matheus Bertelli"),
    ("hills_juta.jpg", "Hiking day in the hills 🥾 #hills #mountains #nature", "Juta, Georgia", "Kristi T"),
    ("scenery_lake_valley.jpg", "Quiet lake hidden in the valley 🏞️ #scenery #lake #nature", "Ha Giang, Vietnam", "Quang Nguyen Vinh"),
    ("car_luxury_mountain.jpg", "Weekend drive on the mountain roads ✨🏎️ #car #luxury #roadtrip", "Swiss Alps", "Andrey Isev"),
    ("hills_green_rock.jpg", "Green hill, blue sky, nothing else needed 💙 #hills #sky #scenery", "Cappadocia, Türkiye", "seyfi durmaz"),
    ("scenery_alpine_trail.jpg", "Trail views that don't feel real 🏔️ #scenery #mountains #hiking", "Bernese Oberland, Switzerland", "Tushar Mahajan"),
]

# Captions of the older drawn scenery posts, so re-running cleans them up.
OLD_CAPTION_STARTS = [
    "Sunset drive through the hills", "Rolling green hills and blue skies", "Mirror lake morning",
    "Misty hill roads", "Found this waterfall hidden", "Midnight drive under the stars",
]

COMMENTS = ["Dream drive 😍", "Those hills though 💚", "Wallpaper material!", "Take me there 🙌",
            "What a view 🔥", "Road trip goals 🚗", "Breathtaking ✨"]


def prepared_jpeg(path):
    """Apply EXIF rotation, cap width at 1080px and re-encode (drops metadata)."""
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        if img.width > 1080:
            img = img.resize((1080, round(img.height * 1080 / img.width)), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=88)
        return buf.getvalue()


class Command(BaseCommand):
    help = "Post real car / hill / scenery photos for a user."

    def add_arguments(self, parser):
        parser.add_argument("--user", default="ananya.codes", help="Username to post as.")

    def handle(self, *args, user, **options):
        try:
            author = User.objects.get(username=user)
        except User.DoesNotExist:
            raise CommandError(f"No user named '{user}'.")

        # Remove earlier scenery posts by this user (drawn or real) before re-adding.
        starts = OLD_CAPTION_STARTS + [caption.split(" #")[0][:30] for _, caption, _, _ in PHOTOS]
        old = [p for p in author.posts.all() if any(p.caption.startswith(s) for s in starts)]
        for post in old:
            post.image.delete(save=False)
            post.delete()
        if old:
            self.stdout.write(f"  removed {len(old)} older scenery posts")

        rng = random.Random()
        others = list(User.objects.exclude(pk=author.pk))
        now = timezone.now()
        for i, (filename, caption, location, photographer) in enumerate(PHOTOS):
            path = PHOTO_DIR / filename
            if not path.exists():
                raise CommandError(f"Missing photo: {path}")
            post = Post(author=author, caption=f"{caption}\n📷 {photographer} / Pexels", location=location,
                        created_at=now - timedelta(minutes=8 + i * 41))
            post.image.save(f"{user}_{filename}", ContentFile(prepared_jpeg(path)), save=False)
            post.save()
            if others:
                post.likes.add(*rng.sample(others, k=rng.randint(2, len(others))))
                for c in rng.sample(others, k=min(2, len(others))):
                    Comment.objects.create(post=post, author=c, text=rng.choice(COMMENTS))
            self.stdout.write(f"  posted {filename}")
        self.stdout.write(self.style.SUCCESS(f"Added {len(PHOTOS)} real scenery posts to @{user}."))
