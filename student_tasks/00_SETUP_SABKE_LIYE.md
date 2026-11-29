# Snapgram project — Setup (har student ke liye, sirf ek baar)

Repo: https://github.com/annieruddhhh/WADCapstone_sem3

Pehle ye file poori padho, phir apni task file kholo (`STUDENT_1_...md`, `STUDENT_2_...md` …).
Har student **alag files** badlega, isliye kisi ka kaam kisi aur se nahi takrayega.

---

## Step 0 — Zaroori cheezein install honi chahiye
- **Python 3.10+** → check: `python3 --version` (Windows: `python --version`)
- **Git** → check: `git --version`
- **GitHub account** jo repo me collaborator ho (`annieruddhhh` ne invite kiya hai — email me invite aaya ho to **Accept** karo).

## Step 1 — Apna naam Git me set karo (sirf pehli baar)
Apna GitHub wala email daalna, taaki commit tumhare profile pe dikhe:
```bash
git config --global user.name "Tumhara Naam"
git config --global user.email "tumhara-github-email@example.com"
```

## Step 2 — Project download (clone) karo
```bash
git clone https://github.com/annieruddhhh/WADCapstone_sem3.git
cd WADCapstone_sem3
```
> Pehli baar push karte waqt GitHub login maangega — browser me login karke **Authorize** kar dena.

## Step 3 — Virtual environment + packages
**Mac / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
**Windows (Command Prompt):**
```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Step 4 — Database aur demo data banao
```bash
python manage.py migrate
python manage.py seed_demo
python manage.py add_scenery
```

## Step 5 — Site chalao
```bash
python manage.py runserver
```
Browser me kholo: http://127.0.0.1:8000/
Demo login: username `ananya.codes`, password `snapdemo123`
(Agar "port already in use" aaye to: `python manage.py runserver 8010` aur http://127.0.0.1:8010/ kholo)

Server band karne ke liye terminal me **Ctrl + C**.

---

## Har baar kaam karne ka tareeka (bahut zaroori)

1. **Latest code lo** (kaam shuru karne se pehle hamesha):
   ```bash
   git checkout main
   git pull
   ```
2. **Apni branch banao** (naam apni task file me likha hai):
   ```bash
   git checkout -b <branch-name>
   ```
3. Apni task file ke hisaab se badlav karo, site chala ke check karo.
4. **Tests chalao** — sab `OK` aana chahiye:
   ```bash
   python manage.py test website
   ```
5. **Commit + push:**
   ```bash
   git add .
   git commit -m "<message jo task file me diya hai>"
   git push -u origin <branch-name>
   ```
6. GitHub repo kholo → upar peeli patti me **"Compare & pull request"** → **Create pull request**.
7. Group ka koi doosra member PR dekhe → **Merge pull request** → **Confirm merge**.

## Galti se bachne ke rules
- ❌ `git push --force` kabhi mat chalana.
- ❌ `db.sqlite3`, `media/`, `venv/` commit mat karna (ye `.gitignore` me hain, apne aap bach jaayenge).
- ✅ Sirf wahi files badlo jo tumhari task file me likhi hain.
- ✅ Koi error aaye to poora error message copy karke group me bhejo.

## Agar "merge conflict" aa jaaye
File me aise dikhega:
```
<<<<<<< HEAD
kisi aur ka code
=======
tumhara code
>>>>>>> tumhari-branch
```
Jo sahi ho wo rakho, `<<<<<<<`, `=======`, `>>>>>>>` wali lines hata do, phir:
```bash
git add .
git commit -m "Resolve merge conflict"
git push
```

## Kaun kab merge kare
Student 1, 2, 3 kisi bhi order me merge kar sakte hain.
**Student 4 sabse last** me — kyunki uska task sabke screenshots README me jodna hai.
