# Student 2 — Explore page: "Popular / Latest" sort buttons

**Tumhara hissa:** Explore page (content page A) aur post detail.
**Files jo tum badloge:** `website/views.py`, `website/templates/website/explore.html`, aur 2 screenshots.
**Branch name:** `student2-explore`

Pehle `00_SETUP_SABKE_LIYE.md` ke Steps 0–5 kar lo.

```bash
git checkout main
git pull
git checkout -b student2-explore
```

---

## Task 1 — View me sorting logic jodo

File kholo: `website/views.py`
`def explore(request):` function ke andar ye **ek line** dhoondo:
```python
    posts = posts.order_by("-like_count", "-created_at") if not (tag or query) else posts
```
Us ek line ko **hata ke** uski jagah ye paste karo (4 spaces indentation dhyan rakhna):
```python
    sort = request.GET.get("sort", "popular")
    if sort == "latest":
        posts = posts.order_by("-created_at")
    elif not (tag or query):
        posts = posts.order_by("-like_count", "-created_at")
```

Phir usi function me neeche `return render(...)` ke andar ye line dhoondo:
```python
        "top_tags": top_hashtags(12),
```
Uske **theek neeche** ye line jodo:
```python
        "sort": sort,
```

## Task 2 — Explore page pe 2 buttons

File kholo: `website/templates/website/explore.html`
Ye block dhoondo (hashtag chips wala):
```html
  <div class="chips">
    <a class="chip {% if not tag and not query %}chip-active{% endif %}" href="{% url 'explore' %}">All</a>
```
Ye `<div class="chips">` jahan **khatam** hota hai (`  </div>`), uske **theek neeche** ye paste karo:
```html

  <div class="chips">
    <a class="chip {% if sort != 'latest' %}chip-active{% endif %}" href="?{% if tag %}tag={{ tag }}&{% elif query %}q={{ query|urlencode }}&{% endif %}sort=popular">🔥 Popular</a>
    <a class="chip {% if sort == 'latest' %}chip-active{% endif %}" href="?{% if tag %}tag={{ tag }}&{% elif query %}q={{ query|urlencode }}&{% endif %}sort=latest">🕒 Latest</a>
  </div>
```

## Task 3 — Check karo
1. `python manage.py runserver` → http://127.0.0.1:8000/explore/
2. **🕒 Latest** dabao → sabse naye posts pehle aane chahiye, button kaala (active) ho jaana chahiye.
3. **🔥 Popular** dabao → sabse zyada likes wale pehle.
4. Kisi hashtag (jaise `#travel`) pe jaake bhi dono buttons try karo.

## Task 4 — Screenshots
Save karo:
- `docs/screenshots/explore.png` — Explore page
- `docs/screenshots/post_detail.png` — kisi bhi post pe click karke uska page
(`docs/screenshots` folder na ho to bana lo.)

## Task 5 — Test, commit, push
```bash
python manage.py test website
git add .
git commit -m "Add Popular and Latest sorting to Explore page"
git push -u origin student2-explore
```
Phir GitHub pe **Compare & pull request** → **Create pull request**. ✅
