# Student 4 — Login/Sign up "Show password" + README (sabse LAST me)

**Tumhara hissa:** Login & Sign Up pages, aur final README (team details + screenshots).
**Files jo tum badloge:** naya `website/static/website/js/password-toggle.js`, `website/templates/website/login.html`, `website/templates/website/signup.html`, `README.md`, aur 2 screenshots.
**Branch name:** `student4-auth-readme`

⚠️ **Part A abhi kar sakte ho. Part B tab karna jab Student 1, 2, 3 ke pull requests merge ho chuke hon.**

Pehle `00_SETUP_SABKE_LIYE.md` ke Steps 0–5 kar lo.

```bash
git checkout main
git pull
git checkout -b student4-auth-readme
```

---

## PART A — "Show / Hide password" button

### Task 1 — Nayi JavaScript file banao
Nayi file banao: `website/static/website/js/password-toggle.js` aur usme ye paste karo:
```js
// Adds a "Show / Hide" button under every password field on the login and sign up forms.
document.querySelectorAll('.auth-form input[type="password"]').forEach(function (input) {
  var btn = document.createElement("button");
  btn.type = "button";
  btn.className = "text-btn small";
  btn.style.justifySelf = "end";
  btn.textContent = "Show";
  btn.addEventListener("click", function () {
    var hidden = input.type === "password";
    input.type = hidden ? "text" : "password";
    btn.textContent = hidden ? "Hide" : "Show";
  });
  input.insertAdjacentElement("afterend", btn);
});
```

### Task 2 — Login page me file jodo
File kholo: `website/templates/website/login.html`
File ke **bilkul end me** (aakhri `{% endblock %}` ke baad) ye line jodo:
```html
{% block scripts %}<script src="{% static 'website/js/password-toggle.js' %}" defer></script>{% endblock %}
```

### Task 3 — Sign up page me file jodo
File kholo: `website/templates/website/signup.html`
1. Pehli line `{% extends "website/base.html" %}` ke **theek neeche** ye line jodo:
   ```html
   {% load static %}
   ```
2. File ke **bilkul end me** ye line jodo:
   ```html
   {% block scripts %}<script src="{% static 'website/js/password-toggle.js' %}" defer></script>{% endblock %}
   ```

### Task 4 — Check karo
1. `python manage.py runserver` (agar pehle se chal raha ho to Ctrl+C karke dobara chalao, aur browser me **Cmd/Ctrl + Shift + R** se refresh karo)
2. http://127.0.0.1:8000/accounts/login/ → password box ke neeche **Show** → dabao to password dikhe, **Hide** dabao to chhup jaaye.
3. Sign up page pe dono password boxes me bhi yahi hona chahiye.

### Task 5 — Screenshots
Save karo:
- `docs/screenshots/login.png`
- `docs/screenshots/signup.png`

### Task 6 — Commit (abhi push mat karo agar baaki log merge nahi hue)
```bash
python manage.py test website
git add .
git commit -m "Add show/hide password button to login and sign up"
```

---

## PART B — README final karo (jab Student 1, 2, 3 merge ho jaayein)

### Task 7 — Latest code apni branch me lao
```bash
git checkout main
git pull
git checkout student4-auth-readme
git merge main
```
(Ab `docs/screenshots/` me home, explore, post_detail, profile, login, signup — 6 screenshots hone chahiye.)

### Task 8 — README me team details
File kholo: `README.md`. Sabse upar wali line:
```
**Student Name:** _your name_  **Roll Number:** _your roll no._  **Section:** _your section_
```
Isko apni team ki details se badlo, jaise:
```markdown
**Team:**
| Name | Roll No. | Section | Part of the project |
|---|---|---|---|
| Naam 1 | ... | ... | Home page |
| Naam 2 | ... | ... | Explore page |
| Naam 3 | ... | ... | Profile page |
| Naam 4 | ... | ... | Login / Sign up, README |
```

### Task 9 — README me screenshots
`README.md` me `## 9. Screenshots` dhoondo. Uske neeche wali line `_Add screenshots of ..._` ko hata ke ye paste karo:
```markdown
| Home | Explore |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Explore](docs/screenshots/explore.png) |

| Post detail | Profile |
|---|---|
| ![Post detail](docs/screenshots/post_detail.png) | ![Profile](docs/screenshots/profile.png) |

| Login | Sign up |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Sign up](docs/screenshots/signup.png) |
```

### Task 10 — Commit + push
```bash
python manage.py test website
git add .
git commit -m "Add team details and screenshots to README"
git push -u origin student4-auth-readme
```
Phir GitHub pe **Compare & pull request** → **Create pull request** → merge. ✅

GitHub pe README kholke check karo ki saari 6 photos dikh rahi hain.
