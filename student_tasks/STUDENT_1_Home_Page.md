# Student 1 — Home page: "How Snapgram works" section

**Tumhara hissa:** Home page (logged-out landing page) aur uski styling.
**Files jo tum badloge:** `website/templates/website/home.html`, `website/static/website/css/style.css`, aur ek naya screenshot.
**Branch name:** `student1-home`

Pehle `00_SETUP_SABKE_LIYE.md` ke Steps 0–5 kar lo.

```bash
git checkout main
git pull
git checkout -b student1-home
```

---

## Task 1 — Home page pe "How Snapgram works" section jodo

File kholo: `website/templates/website/home.html`

Ye line dhoondo (Ctrl+F → `Featured posts`):
```html
<section class="section">
  <div class="section-head">
    <h2>Featured posts</h2>
```
**Iss `<section class="section">` ke theek UPAR** ye poora code paste karo:
```html
<section class="section">
  <div class="section-head">
    <h2>How Snapgram works</h2>
  </div>
  <div class="steps">
    <div class="card step">
      <span class="step-num">1</span>
      <h3>Create an account</h3>
      <p class="muted">Sign up with your email in a few seconds.</p>
    </div>
    <div class="card step">
      <span class="step-num">2</span>
      <h3>Share photos</h3>
      <p class="muted">Upload pictures with captions, #hashtags and a location.</p>
    </div>
    <div class="card step">
      <span class="step-num">3</span>
      <h3>Connect with friends</h3>
      <p class="muted">Follow people, like, comment and chat in messages.</p>
    </div>
  </div>
  <p class="center"><a href="{% url 'signup' %}" class="btn btn-primary">Get started</a></p>
</section>

```

## Task 2 — Iski styling (CSS)

File kholo: `website/static/website/css/style.css`
File ke **bilkul end me** (sabse neeche) ye paste karo:
```css

/* ---------- How it works (home page) ---------- */
.steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.step { padding: 20px; display: grid; gap: 6px; align-content: start; }
.step-num {
  width: 32px; height: 32px; border-radius: 50%; background: var(--ring); color: #fff;
  font-weight: 700; display: flex; align-items: center; justify-content: center;
}
.step h3 { font-size: 16px; }
```

## Task 3 — Check karo
1. `python manage.py runserver`
2. Home page sirf **logged-out** dikhti hai — agar logged in ho to left neeche ☰ → **Log out**.
3. http://127.0.0.1:8000/ pe "How Snapgram works" ke 3 cards dikhne chahiye, aur **Get started** button Sign up page kholna chahiye.
4. Browser ko patla (mobile size) karke bhi dekho — cards ek ke neeche ek aane chahiye.

## Task 4 — Screenshot
Home page ka screenshot lo aur project me iss naam se save karo:
`docs/screenshots/home.png`
(`docs/screenshots` folder na ho to bana lo.)

## Task 5 — Test, commit, push
```bash
python manage.py test website
git add .
git commit -m "Add How Snapgram works section to home page"
git push -u origin student1-home
```
Phir GitHub pe **Compare & pull request** → **Create pull request**. ✅
