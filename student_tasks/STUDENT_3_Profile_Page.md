# Student 3 — Profile page: "Joined" date + Share button

**Tumhara hissa:** Profile page (content page B/C), followers/following.
**Files jo tum badloge:** `website/templates/website/profile.html`, aur ek screenshot.
**Branch name:** `student3-profile`

Pehle `00_SETUP_SABKE_LIYE.md` ke Steps 0–5 kar lo.

```bash
git checkout main
git pull
git checkout -b student3-profile
```

---

## Task 1 — "Joined <month year>" dikhao

File kholo: `website/templates/website/profile.html`
Ye line dhoondo (Ctrl+F → `profile-link`):
```html
        {% if profile_user.profile.website %}<a href="{{ profile_user.profile.website }}" class="profile-link" ...
```
Uske **theek neeche** (aur `</div>` se pehle) ye line jodo:
```html
        <span class="muted small">📅 Joined {{ profile_user.date_joined|date:"F Y" }}</span>
```

## Task 2 — "Share profile" button (WhatsApp pe link bhejne ke liye)

Usi file me ye line dhoondo (Ctrl+F → `endif %}` jo `profile-buttons` ke andar sabse last hai):
```html
            <a href="{% url 'login' %}?next={{ request.path }}" class="btn btn-primary btn-sm">Follow</a>
          {% endif %}
        </div>
```
`{% endif %}` aur `</div>` ke **beech me** ye line jodo:
```html
          <a href="https://wa.me/?text={{ request.build_absolute_uri|urlencode }}" class="btn btn-grey btn-sm" target="_blank" rel="noopener">Share</a>
```
Toh ab wo hissa aisa dikhega:
```html
            <a href="{% url 'login' %}?next={{ request.path }}" class="btn btn-primary btn-sm">Follow</a>
          {% endif %}
          <a href="https://wa.me/?text={{ request.build_absolute_uri|urlencode }}" class="btn btn-grey btn-sm" target="_blank" rel="noopener">Share</a>
        </div>
```

## Task 3 — Check karo
1. `python manage.py runserver` → http://127.0.0.1:8000/aarav.travels/
2. Bio ke neeche "📅 Joined November 2026" jaisa dikhna chahiye.
3. Buttons me **Share** dikhna chahiye — dabane pe WhatsApp (web) naye tab me profile link ke saath khulna chahiye.
4. Login karke apni profile (`ananya.codes`) pe bhi Share button aur Joined date check karo.

## Task 4 — Screenshot
Save karo: `docs/screenshots/profile.png` — kisi bhi profile page ka.
(`docs/screenshots` folder na ho to bana lo.)

## Task 5 — Test, commit, push
```bash
python manage.py test website
git add .
git commit -m "Show joined date and Share button on profile page"
git push -u origin student3-profile
```
Phir GitHub pe **Compare & pull request** → **Create pull request**. ✅
