import re

from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Count, Exists, Max, OuterRef, Prefetch, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    AccountForm,
    CommentForm,
    LoginForm,
    MessageForm,
    PostForm,
    ProfileForm,
    SignUpForm,
    StoryForm,
)
from .models import HASHTAG_RE, Comment, Follow, Message, Notification, Post, Story


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def annotated_posts(user, queryset=None):
    """Posts with like/comment counts and, for a logged-in user, liked/saved flags."""
    qs = (queryset if queryset is not None else Post.objects.all()).select_related(
        "author", "author__profile"
    )
    qs = qs.annotate(
        like_count=Count("likes", distinct=True),
        comment_count=Count("comments", distinct=True),
    )
    if user.is_authenticated:
        qs = qs.annotate(
            is_liked=Exists(Post.likes.through.objects.filter(post_id=OuterRef("pk"), user_id=user.pk)),
            is_saved=Exists(Post.saved_by.through.objects.filter(post_id=OuterRef("pk"), user_id=user.pk)),
        )
    return qs.order_by("-created_at")


def following_ids(user):
    return list(Follow.objects.filter(follower=user).values_list("following_id", flat=True))


def suggested_users(user, limit=5):
    qs = User.objects.select_related("profile").filter(is_active=True)
    mine = []
    if user.is_authenticated:
        mine = following_ids(user)
        qs = qs.exclude(pk=user.pk).exclude(pk__in=mine)
    people = list(qs.annotate(n_followers=Count("follower_set")).order_by("-n_followers", "username")[:limit])
    # "Followed by x" — someone you follow who follows this person.
    for person in people:
        link = (Follow.objects.filter(following=person, follower_id__in=mine)
                .select_related("follower").order_by("-created_at").first()) if mine else None
        person.followed_by = link.follower.username if link else ""
    return people


def story_users(user):
    """Users with active stories, in the order shown in the stories bar."""
    active = Story.objects.active()
    qs = User.objects.filter(stories__in=active).distinct().select_related("profile")
    if user.is_authenticated:
        allowed = following_ids(user) + [user.pk]
        qs = qs.filter(pk__in=allowed)
    users = list(qs.annotate(latest=Max("stories__created_at")).order_by("-latest"))
    if user.is_authenticated:
        users.sort(key=lambda u: u.pk != user.pk)  # your own story first
    return users


def safe_next(request, fallback):
    target = request.POST.get("next") or request.GET.get("next")
    if target and url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        return target
    return fallback


def form_data(request):
    """Bind forms on POST even when the submitted body is empty (so errors show)."""
    if request.method == "POST":
        return request.POST, request.FILES
    return None, None


def is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


# ---------------------------------------------------------------------------
# Home / feed
# ---------------------------------------------------------------------------

def home(request):
    if not request.user.is_authenticated:
        featured = annotated_posts(request.user).order_by("-like_count", "-created_at")[:9]
        return render(request, "website/home.html", {
            "featured_posts": featured,
            "top_tags": top_hashtags(8),
            "creators": suggested_users(request.user, limit=6),
        })

    ids = following_ids(request.user) + [request.user.pk]
    feed_qs = annotated_posts(request.user, Post.objects.filter(author_id__in=ids)).prefetch_related(
        Prefetch("comments", queryset=Comment.objects.select_related("author").order_by("-created_at"))
    )
    page = Paginator(feed_qs, 6).get_page(request.GET.get("page"))
    return render(request, "website/feed.html", {
        "page_obj": page,
        "story_users": story_users(request.user),
        "suggestions": suggested_users(request.user),
        "comment_form": CommentForm(),
    })


def top_hashtags(limit=10):
    counts = {}
    for caption in Post.objects.values_list("caption", flat=True):
        for tag in {t.lower() for t in HASHTAG_RE.findall(caption)}:
            counts[tag] = counts.get(tag, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]


# ---------------------------------------------------------------------------
# Explore & search (content page A)
# ---------------------------------------------------------------------------


def explore(request):
    query = request.GET.get("q", "").strip()
    tag = re.sub(r"\W", "", request.GET.get("tag", "")).lower()
    sort = request.GET.get("sort", "popular")

    posts = annotated_posts(request.user)
    users = []

    if tag:
        posts = posts.filter(caption__iregex=rf"#{tag}\b")
    elif query:
        users = User.objects.select_related("profile").filter(
            Q(username__icontains=query) | Q(profile__full_name__icontains=query)
        )[:12]
        posts = posts.filter(
            Q(caption__icontains=query)
            | Q(location__icontains=query)
            | Q(author__username__icontains=query)
        )

    if sort == "latest":
        posts = posts.order_by("-created_at")
    elif not (tag or query):
        posts = posts.order_by("-like_count", "-created_at")

    page = Paginator(posts, 15).get_page(request.GET.get("page"))

    return render(request, "website/explore.html", {
        "page_obj": page,
        "query": query,
        "tag": tag,
        "users": users,
        "top_tags": top_hashtags(12),
        "sort": sort,
    })



# ---------------------------------------------------------------------------
# Posts (content page B: post detail)
# ---------------------------------------------------------------------------

def post_detail(request, pk):
    post = get_object_or_404(annotated_posts(request.user), pk=pk)
    comments = post.comments.select_related("author", "author__profile")
    form = CommentForm()

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.info(request, "Log in to comment on posts.")
            return redirect(f"{reverse('login')}?next={post.get_absolute_url()}")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post, comment.author = post, request.user
            comment.save()
            Notification.notify(recipient=post.author, actor=request.user, verb=Notification.COMMENT,
                                post=post, comment_text=comment.text)
            return redirect(safe_next(request, post.get_absolute_url()))
        messages.error(request, form.errors["text"][0])
        return redirect(safe_next(request, post.get_absolute_url()))

    more = annotated_posts(request.user, post.author.posts.exclude(pk=post.pk))[:6]
    is_following = request.user.is_authenticated and Follow.objects.filter(
        follower=request.user, following=post.author).exists()
    return render(request, "website/post_detail.html", {
        "post": post,
        "comments": comments,
        "comment_form": form,
        "more_posts": more,
        "is_following": is_following,
    })


@login_required
def post_create(request):
    form = PostForm(*form_data(request))
    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Your post has been shared.")
            return redirect(post)
        messages.error(request, "Please fix the errors below.")
    return render(request, "website/post_create.html", {"form": form})


@login_required
@require_POST
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.image.delete(save=False)
    post.delete()
    messages.success(request, "Post deleted.")
    return redirect("profile", username=request.user.username)


@require_POST
def post_like(request, pk):
    if not request.user.is_authenticated:
        if is_ajax(request):
            return JsonResponse({"login_url": reverse("login")}, status=401)
        return redirect("login")
    post = get_object_or_404(Post, pk=pk)
    if post.likes.filter(pk=request.user.pk).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
        Notification.notify(recipient=post.author, actor=request.user, verb=Notification.LIKE, post=post)
    if is_ajax(request):
        return JsonResponse({"liked": liked, "count": post.likes.count()})
    return redirect(safe_next(request, post.get_absolute_url()))


@require_POST
def post_save(request, pk):
    if not request.user.is_authenticated:
        if is_ajax(request):
            return JsonResponse({"login_url": reverse("login")}, status=401)
        return redirect("login")
    post = get_object_or_404(Post, pk=pk)
    if post.saved_by.filter(pk=request.user.pk).exists():
        post.saved_by.remove(request.user)
        saved = False
    else:
        post.saved_by.add(request.user)
        saved = True
    if is_ajax(request):
        return JsonResponse({"saved": saved})
    return redirect(safe_next(request, post.get_absolute_url()))


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if request.user not in (comment.author, comment.post.author):
        raise Http404
    post_url = comment.post.get_absolute_url()
    comment.delete()
    return redirect(safe_next(request, post_url))


# ---------------------------------------------------------------------------
# Profiles (content page C)
# ---------------------------------------------------------------------------

def profile(request, username, tab="posts"):
    profile_user = get_object_or_404(User.objects.select_related("profile"), username=username)
    is_owner = request.user == profile_user

    if tab == "saved":
        if not is_owner:
            return redirect("profile", username=username)
        posts = annotated_posts(request.user, profile_user.saved_posts.all())
    elif tab == "tagged":
        posts = annotated_posts(request.user, Post.objects.filter(caption__icontains=f"@{username}"))
    else:
        posts = annotated_posts(request.user, profile_user.posts.all())

    is_following = request.user.is_authenticated and Follow.objects.filter(
        follower=request.user, following=profile_user).exists()
    return render(request, "website/profile.html", {
        "profile_user": profile_user,
        "posts": posts,
        "tab": tab,
        "is_owner": is_owner,
        "is_following": is_following,
        "post_count": profile_user.posts.count(),
        "follower_count": profile_user.follower_set.count(),
        "following_count": profile_user.following_set.count(),
    })


def follow_list(request, username, kind):
    profile_user = get_object_or_404(User, username=username)
    if kind == "followers":
        people = User.objects.filter(following_set__following=profile_user)
    else:
        people = User.objects.filter(follower_set__follower=profile_user)
    people = people.select_related("profile").order_by("username")
    my_following = set(following_ids(request.user)) if request.user.is_authenticated else set()
    return render(request, "website/follow_list.html", {
        "profile_user": profile_user,
        "people": people,
        "kind": kind,
        "my_following": my_following,
    })


@require_POST
def follow_toggle(request, username):
    if not request.user.is_authenticated:
        return redirect(f"{reverse('login')}?next={reverse('profile', args=[username])}")
    target = get_object_or_404(User, username=username)
    if target == request.user:
        messages.error(request, "You can't follow yourself.")
    else:
        existing = Follow.objects.filter(follower=request.user, following=target)
        if existing.exists():
            existing.delete()
        else:
            Follow.objects.create(follower=request.user, following=target)
            Notification.notify(recipient=target, actor=request.user, verb=Notification.FOLLOW)
    return redirect(safe_next(request, reverse("profile", args=[username])))


@login_required
def edit_profile(request):
    profile_obj = request.user.profile
    if request.method == "POST":
        pform = ProfileForm(request.POST, request.FILES, instance=profile_obj)
        aform = AccountForm(request.POST, instance=request.user)
        if pform.is_valid() and aform.is_valid():
            pform.save()
            aform.save()
            messages.success(request, "Profile saved.")
            return redirect("profile", username=request.user.username)
        messages.error(request, "Please fix the errors below.")
    else:
        pform = ProfileForm(instance=profile_obj)
        aform = AccountForm(instance=request.user)
    return render(request, "website/edit_profile.html", {"pform": pform, "aform": aform})


# ---------------------------------------------------------------------------
# Stories
# ---------------------------------------------------------------------------

@login_required
def story_create(request):
    form = StoryForm(*form_data(request))
    if request.method == "POST":
        if form.is_valid():
            story = form.save(commit=False)
            story.author = request.user
            story.save()
            messages.success(request, "Your story is live for the next 24 hours.")
            return redirect("home")
        messages.error(request, "Please choose a valid image.")
    return render(request, "website/story_create.html", {"form": form})


def story_view(request, username):
    owner = get_object_or_404(User.objects.select_related("profile"), username=username)
    stories = list(owner.stories.active())
    if not stories:
        messages.info(request, f"{username} has no active stories.")
        return redirect("profile", username=username)

    order = [u.username for u in story_users(request.user)]
    next_url = reverse("home")
    if username in order:
        idx = order.index(username)
        if idx + 1 < len(order):
            next_url = reverse("story_view", args=[order[idx + 1]])
    return render(request, "website/story_view.html", {
        "owner": owner, "stories": stories, "next_url": next_url,
    })


# ---------------------------------------------------------------------------
# Notifications & direct messages
# ---------------------------------------------------------------------------

@login_required
def notifications(request):
    items = list(request.user.notifications.select_related("actor", "actor__profile", "post")[:50])
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, "website/notifications.html", {
        "items": items,
        "my_following": set(following_ids(request.user)),
    })


def conversation_partners(user):
    msgs = Message.objects.filter(Q(sender=user) | Q(recipient=user)).select_related(
        "sender__profile", "recipient__profile").order_by("-created_at")
    seen, partners = set(), []
    for m in msgs:
        other = m.recipient if m.sender == user else m.sender
        if other.pk not in seen:
            seen.add(other.pk)
            unread = not m.is_read and m.recipient == user
            partners.append({"user": other, "last": m, "unread": unread})
    return partners


@login_required
def inbox(request):
    to = request.GET.get("to", "").strip().lstrip("@")
    if to:
        if User.objects.filter(username=to).exclude(pk=request.user.pk).exists():
            return redirect("thread", username=to)
        messages.error(request, f"No user found with username “{to}”.")
    return render(request, "website/inbox.html", {
        "partners": conversation_partners(request.user),
        "suggestions": suggested_users(request.user, limit=8),
    })


@login_required
def thread(request, username):
    other = get_object_or_404(User.objects.select_related("profile"), username=username)
    if other == request.user:
        return redirect("inbox")
    form = MessageForm(*form_data(request))
    if request.method == "POST":
        if form.is_valid():
            msg = form.save(commit=False)
            msg.sender, msg.recipient = request.user, other
            msg.save()
            return redirect("thread", username=username)
        messages.error(request, "Message cannot be empty.")
    convo = Message.objects.filter(
        Q(sender=request.user, recipient=other) | Q(sender=other, recipient=request.user)
    ).select_related("sender")
    convo.filter(recipient=request.user, is_read=False).update(is_read=True)
    return render(request, "website/inbox.html", {
        "partners": conversation_partners(request.user),
        "other": other,
        "convo": convo,
        "form": form,
    })


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(*form_data(request))
    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f"Welcome to Snapgram, {user.profile.display_name}! Your account was created.")
            return redirect("home")
        messages.error(request, "Sign up failed. Please correct the highlighted fields.")
    return render(request, "website/signup.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = LoginForm(request, *form_data(request))
    if request.method == "POST":
        if form.is_valid():
            auth_login(request, form.user)
            messages.success(request, f"Logged in as @{form.user.username}.")
            return redirect(safe_next(request, reverse("home")))
    return render(request, "website/login.html", {"form": form, "next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    auth_logout(request)
    target = safe_next(request, reverse("home"))
    if target == reverse("login"):
        messages.info(request, "Log in with another account.")
    else:
        messages.success(request, "You have been logged out.")
    return redirect(target)


# ---------------------------------------------------------------------------
# Static info pages (footer links)
# ---------------------------------------------------------------------------

def about(request):
    stats = {
        "users": User.objects.count(),
        "posts": Post.objects.count(),
        "comments": Comment.objects.count(),
    }
    return render(request, "website/about.html", {"stats": stats})


def help_page(request):
    return render(request, "website/help.html")


def privacy(request):
    return render(request, "website/privacy.html")
