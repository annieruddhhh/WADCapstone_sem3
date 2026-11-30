# Snapgram — Django Photo-Sharing Web App

**Student Name:** _your name_  **Roll Number:** _your roll no._  **Section:** _your section_

## 1. Project Objective
Build a multi-page Django website inspired by a real website. Snapgram is a photo-sharing
social network modelled on the layout and user experience of Instagram's web app, with its
own name, logo, text and generated images (no official logos or copyrighted assets are used).

It demonstrates Django URL routing, function-based views, template inheritance
(`base.html` + child templates), static files, ORM models, forms with server-side
validation, CSRF protection, the messages framework and Django's built-in authentication
(passwords are hashed, never stored as plain text).

## 2. Website Theme / Reference
- **Theme:** social photo sharing
- **Reference:** Instagram (web) — top header with search and icons, stories bar, feed
  cards, explore grid, profile grid, post detail split view, direct messages.

## 3. Features and Pages

| Page | URL | What it shows |
|---|---|---|
| **Home** (default landing) | `/` | Logged out: hero banner with phone mock-up, Log in / Sign up, trending hashtag categories, featured posts, popular creators. Logged in: stories bar, feed of followed users, suggestions sidebar. |
| **Explore** (content page A) | `/explore/` | Search (users, captions, places), hashtag category chips, grid of posts. `?tag=travel`, `?q=mumbai` |
| **Post detail** (content page B) | `/p/<id>/` | Large photo, caption, comments, like / save / share, comment form, "More posts from…" grid |
| **Profile** (content page C) | `/<username>/` | Avatar, stats, bio, Follow / Message buttons, Posts / Saved / Tagged tabs |
| Followers / Following | `/<username>/followers/` | Lists with follow buttons |
| Create post | `/create/` | Image upload with live preview, caption, location |
| Stories | `/stories/<username>/`, `/stories/create/` | Auto-advancing story viewer, 24-hour stories |
| Notifications | `/notifications/` | Likes, comments and new followers |
| Direct messages | `/direct/inbox/`, `/direct/t/<username>/` | One-to-one chat |
| Edit profile | `/accounts/edit/` | Photo, name, email, website, bio |
| **Login** | `/accounts/login/` | Username *or* email + password, link to Sign up and Home |
| **Sign Up** | `/accounts/signup/` | Email, full name, username, password, confirm password, link to Login and Home |
| About / Help / Privacy | `/about/`, `/help/`, `/privacy/` | Footer info pages |

Extra interactions: AJAX like & save (no page reload), double-click a photo to like,
#hashtag and @mention links in captions, unread badges in the header, toast messages,
responsive layout with a mobile bottom tab bar, dark mode follows the OS setting.

## 4. Navigation Flow
```
Home ──► Explore ──► Post detail ──► Profile ──► Followers / Following
  │         │  ▲            │            │
  │         └──┘ (#hashtag) └─► Profile  └─► Message ──► Direct chat
  ├──► Featured post card ──► Post detail
  ├──► Creator card ──► Profile
  ├──► Log in ◄──► Sign up   (both link back to Home)
  └── Every page: logo / Home link in header + footer links ──► Home
```

## 5. Technologies Used
Python 3, Django 5.2, SQLite, Pillow (image uploads + demo image generation), HTML5,
CSS3 (custom, no framework), vanilla JavaScript.

## 6. Project Structure
```
DJANGO PROJECT/
├── manage.py
├── requirements.txt
├── snapgram/                 # project configuration
│   ├── settings.py
│   └── urls.py
└── website/                  # Django app
    ├── models.py             # Profile, Follow, Post, Comment, Story, Message, Notification
    ├── forms.py              # SignUpForm, LoginForm, PostForm, CommentForm, …
    ├── views.py
    ├── urls.py
    ├── admin.py
    ├── context_processors.py # unread badge counts for the header
    ├── tests.py
    ├── migrations/
    ├── management/commands/seed_demo.py
    ├── templatetags/snap_tags.py
    ├── templates/website/
    │   ├── base.html  home.html  feed.html  explore.html  post_detail.html
    │   ├── profile.html  follow_list.html  post_create.html  edit_profile.html
    │   ├── story_create.html  story_view.html  notifications.html  inbox.html
    │   ├── login.html  signup.html  about.html  help.html  privacy.html
    │   └── partials/ (post_card, post_grid, avatar, field)
    └── static/website/
        ├── css/style.css
        ├── js/app.js
        └── images/logo-mark.svg
```

## 7. How to Run
```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # demo users, posts, stories, messages
python manage.py runserver
```
Open http://127.0.0.1:8000/

**Demo accounts** (created by `seed_demo`): `ananya.codes`, `aarav.travels`, `priya.eats`,
`rohan.clicks`, `meera.art`, `kabir.fit`, `ishaan.music`, `zoya.style` — password
`snapdemo123`. You can also create your own account on the Sign Up page.

- `python manage.py add_scenery` posts 9 real car / hill / scenery photos to `ananya.codes` (`--user <name>` for another account).
- Stories expire after 24 hours. Run `python manage.py seed_demo` again to refresh the demo stories.
- `python manage.py seed_demo --reset` deletes and recreates all demo data.
- Admin panel: `python manage.py createsuperuser`, then visit `/admin/`.
- Run tests: `python manage.py test website`

### Live demo (Vercel)
The site is deployed at **https://snapgram-phi-eosin.vercel.app**.

To deploy again (needs the [Vercel CLI](https://vercel.com/docs/cli) and access to the Vercel project):
```bash
# 1. Build the bundled demo data the live site starts from (folder is not in git)
rm -rf vercel_data && mkdir vercel_data
SNAPGRAM_DATA_DIR=vercel_data python manage.py migrate
SNAPGRAM_DATA_DIR=vercel_data python manage.py seed_demo
SNAPGRAM_DATA_DIR=vercel_data python manage.py add_scenery

# 2. Deploy (DJANGO_SECRET_KEY is stored as a secret in the Vercel project)
vercel deploy --prod
```
How it works: `vercel.json` runs `snapgram/wsgi.py` as a Python function, WhiteNoise serves the
CSS/JS, and Django serves the photos. Vercel's disk is read-only, so each server instance copies
`vercel_data/` into `/tmp` when it starts. **Limitation:** sign-ups, likes, comments and uploads on
the live site are temporary — they reset to the demo data whenever Vercel restarts the instance.
A hosted database (e.g. PostgreSQL) would be needed to keep them permanently.

## 8. Form Handling & Security
- Login and Sign Up use `POST` with `{% csrf_token %}`; all other state changes (like, follow, comment, delete, logout) are POST too.
- Server-side validation: required fields, valid email, unique email/username, username format, password and confirm password must match, Django password validators (length, common, numeric).
- Passwords are hashed by `User.objects.create_user` (PBKDF2). Authentication is real and uses `django.contrib.auth`.
- Clear success / error messages are shown after each submission.

## 9. Screenshots
_Add screenshots of Home, Explore, Post detail, Profile, Login and Sign Up here._

## 10. Image Credits
The car, hill and scenery photos in `website/demo_photos/` are from [Pexels](https://www.pexels.com)
and are used under the free [Pexels License](https://www.pexels.com/license/). The
`seed_demo` command also uses Pexels photos for every demo post and story
(`website/demo_photos/seed/`); only the profile avatars are drawn with Pillow.

| File | Photographer | Source |
|---|---|---|
| car_mountain_highway.jpg | Guilherme Rossi | https://www.pexels.com/photo/1681392/ |
| car_red_suv.jpg | Matheus Bertelli | https://www.pexels.com/photo/19922992/ |
| car_luxury_mountain.jpg | Andrey Isev | https://www.pexels.com/photo/40968802/ |
| hills_clouds.jpg | Adrien Olichon | https://www.pexels.com/photo/18366266/ |
| hills_juta.jpg | Kristi T | https://www.pexels.com/photo/32386566/ |
| hills_green_rock.jpg | seyfi durmaz | https://www.pexels.com/photo/8226129/ |
| scenery_rice_terraces.jpg | Quang Nguyen Vinh | https://www.pexels.com/photo/14035699/ |
| scenery_lake_valley.jpg | Quang Nguyen Vinh | https://www.pexels.com/photo/6872136/ |
| scenery_alpine_trail.jpg | Tushar Mahajan | https://www.pexels.com/photo/39416022/ |


**Demo post & story photos (`website/demo_photos/seed/`)**

| File | Photographer | Source |
|---|---|---|
| seed/aarav_0.jpg | RAHUL KUJUR | https://www.pexels.com/photo/32464426/ |
| seed/aarav_1.jpg | happy y | https://www.pexels.com/photo/38928512/ |
| seed/aarav_2.jpg | Mhmd Sedky | https://www.pexels.com/photo/3286807/ |
| seed/priya_0.jpg | Ioana Motoc | https://www.pexels.com/photo/12815077/ |
| seed/priya_1.jpg | Яна Шабала | https://www.pexels.com/photo/15085069/ |
| seed/priya_2.jpg | pierre matile | https://www.pexels.com/photo/36870366/ |
| seed/rohan_0.jpg | Vijit Bagh | https://www.pexels.com/photo/5414582/ |
| seed/rohan_1.jpg | Nandu Vasudevan | https://www.pexels.com/photo/13554745/ |
| seed/rohan_2.jpg | Vivek Kumar | https://www.pexels.com/photo/4611244/ |
| seed/meera_0.jpg | Steve A Johnson | https://www.pexels.com/photo/30727825/ |
| seed/meera_1.jpg | Landiva Weber | https://www.pexels.com/photo/34937101/ |
| seed/meera_2.jpg | Steve A Johnson | https://www.pexels.com/photo/30580212/ |
| seed/kabir_0.jpg | VANNGO Ng | https://www.pexels.com/photo/33874841/ |
| seed/kabir_1.jpg | Nathan Cowley | https://www.pexels.com/photo/1199607/ |
| seed/ananya_0.jpg | Mathews Jumba | https://www.pexels.com/photo/5242012/ |
| seed/ananya_1.jpg | Nikhil Soni | https://www.pexels.com/photo/16230157/ |
| seed/ishaan_0.jpg | Mushtaq Hussain | https://www.pexels.com/photo/11865671/ |
| seed/ishaan_1.jpg | Vizi Kata | https://www.pexels.com/photo/38780318/ |
| seed/zoya_0.jpg | cottonbro studio | https://www.pexels.com/photo/3927390/ |
| seed/zoya_1.jpg | Naveen George Joseph | https://www.pexels.com/photo/28136751/ |
| seed/zoya_2.jpg | cottonbro studio | https://www.pexels.com/photo/6580004/ |
| seed/story_0.jpg | shyam mishra | https://www.pexels.com/photo/13523793/ |
| seed/story_1.jpg | Oleg Melevych | https://www.pexels.com/photo/9195720/ |
| seed/story_2.jpg | Mahmoud Nawawy | https://www.pexels.com/photo/11290329/ |
| seed/story_3.jpg | Edu Raw | https://www.pexels.com/photo/21299269/ |
| seed/story_4.jpg | Rahul Sapra | https://www.pexels.com/photo/12436185/ |
| seed/story_5.jpg | Devyn Breslin | https://www.pexels.com/photo/15149448/ |
| seed/story_6.jpg | Grisha Besko | https://www.pexels.com/photo/16388186/ |
| seed/story_7.jpg | Radis B | https://www.pexels.com/photo/16997489/ |
| seed/story_8.jpg | Furkan Elveren | https://www.pexels.com/photo/15307345/ |
| seed/story_9.jpg | Ali Eren Akkaya | https://www.pexels.com/photo/32470664/ |
| seed/story_10.jpg | SAULO LEITE | https://www.pexels.com/photo/30729170/ |
| seed/story_11.jpg | Ron Lach | https://www.pexels.com/photo/9644820/ |

## 11. Known Limitations / Future Improvements
- No video posts / reels; no email-based password reset.
- Direct messages refresh on send (no WebSockets / real-time updates).
- SQLite and the development server are for local use only — not production-ready.
