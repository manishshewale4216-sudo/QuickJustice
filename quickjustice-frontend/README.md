# QUICKJUSTICE Frontend

This folder contains a static frontend scaffold for the QUICKJUSTICE project (Landing, Auth, Dashboard, Complaint form).

Preview locally:

```bash
# from this folder
python -m http.server 8000
# then open http://localhost:8000/index.html
```

Files:
- index.html — Landing page
- login.html / register.html — Auth pages (frontend only)
- complaint.html — Complaint registration UI with evidence upload preview
- dashboard.html — Mock dashboard
- css/style.css — Custom styles
- js/main.js — Frontend interactions (jQuery)

Notes:
- This is a static prototype. Integrate with Django REST API for full functionality (auth, file uploads, AI analysis).
- Replace placeholders (CAPTCHA, reCAPTCHA, file-virus scanning) with backend integrations before production.
