# DOUR INTERNET — Customer Portal (Final)

এই Project সম্পূর্ণ আলাদা Customer Website। এটি বর্তমান Python Tkinter Admin Software-এর সঙ্গে কোনো API, Database বা file share করে না।

## Final Features

- Login ছাড়া Public Website ব্যবহার
- Home Packages এবং Corporate Packages আলাদা Section
- New Connection Request
- Complaint Submission (Customer ID + Mobile Number required)
- Office phone, address এবং WhatsApp contact link
- Responsive mobile / tablet / desktop layout
- CSRF protection, basic per-IP rate limit, form validation, honeypot spam field
- Local development-এ SQLite; production-এ PostgreSQL (`DATABASE_URL`)
- Health check endpoint: `/health`

## Package List

### Home
- Songram 1 — 20 Mbps — ৳525
- Somvabona 2 — 30 Mbps — ৳683
- Anando 3 — 40 Mbps — ৳840
- Ullash 4 — 70 Mbps — ৳1,050
- Hallor 5 — 120 Mbps — ৳1,575
- Durbar (Public IP) — 150 Mbps — ৳2,100

### Corporate
- Corporate 20 — 20 Mbps — ৳5,000
- Corporate 50 — 50 Mbps — ৳8,000
- Corporate 100 — 100 Mbps — ৳12,000
- Corporate 150 — 150 Mbps — ৳16,000
- Corporate 200 — 200 Mbps — ৳20,000

সব Corporate Package-এ:
- Dedicated Bandwidth (1:1)
- Static Public IP
- Business Priority Support
- 24/7 Technical Support

## Windows-এ Local Run

1. ZIP Extract করুন।
2. Python 3.10 বা নতুন সংস্করণ ইনস্টল করুন (ইনস্টল করার সময় "Add Python to PATH" নির্বাচন করুন)।
3. `setup.bat`-এ double-click করুন। এটি virtual environment তৈরি করে dependency install করবে।
4. Setup শেষ হলে `run.bat`-এ double-click করুন।
5. Browser-এ `http://127.0.0.1:5000` খুলবে।
6. বন্ধ করতে Command Prompt window-তে `Ctrl + C` চাপুন।

প্রথমবার Setup-এর সময় Internet প্রয়োজন হবে, কারণ Python package install হবে।

## Public Internet-এ Free Hosting

এই Project Render Web Service + Neon PostgreSQL-এর জন্য প্রস্তুত।

### A. GitHub-এ Project Upload
1. GitHub account-এ sign in করুন।
2. New repository তৈরি করুন, যেমন `dour-internet-customer-portal`।
3. ZIP Extract করা folder-এর সব Project file repository-তে upload করুন।
4. `.env`, `venv`, `portal_local.db` upload করবেন না (`.gitignore` এগুলো বাদ রাখে)।

### B. Neon-এ PostgreSQL Database
1. https://neon.com/ এ account তৈরি করুন।
2. New Project তৈরি করুন।
3. Dashboard থেকে connection string কপি করুন। এটি secret; কাউকে প্রকাশ করবেন না।
4. Connection string-এ `sslmode=require` থাকা নিশ্চিত করুন।

### C. Render-এ Deploy
1. https://render.com/ এ account তৈরি করুন।
2. New → Blueprint নির্বাচন করে GitHub repository connect করুন, অথবা New → Web Service নির্বাচন করুন।
3. `render.yaml` ব্যবহার করলে Render প্রয়োজনীয় service settings পড়বে।
4. Environment variable `DATABASE_URL`-এ Neon-এর PostgreSQL connection string বসান।
5. `SECRET_KEY` Render-এ generated value হিসেবে রাখুন; `.env` বা source code-এ প্রকাশ করবেন না।
6. Deploy করুন। সফল হলে Render একটি public `onrender.com` URL দেবে।
7. URL খুলে Home/Corporate package, request form এবং complaint form পরীক্ষা করুন।

Render service-এর নাম আগে থেকেই নেওয়া থাকলে Render অন্য subdomain দিতে পারে। `dour-internet-customer-portal.onrender.com` নিশ্চিত URL নয়।

## Free Hosting-এর গুরুত্বপূর্ণ সীমাবদ্ধতা

- Render Free Web Service 15 মিনিট inbound traffic না পেলে sleep করে; পরের visitor-এর প্রথম load-এ প্রায় এক মিনিট লাগতে পারে।
- Render Free Web Service-এর local filesystem স্থায়ী নয়। তাই live customer request-এর জন্য SQLite নয়, Neon PostgreSQL-এর `DATABASE_URL` ব্যবহার করুন।
- Neon Free-তে বর্তমানে 1 GB storage, 100 CU-hours/project/month এবং 5 GB network transfer/project/month আছে; compute 5 মিনিট idle থাকলে scale-to-zero হয়। Quota শেষ হলে পরের billing period পর্যন্ত database compute suspend হতে পারে।
- Neon Free-তে independent scheduled backup নেই। তাই বাস্তব ব্যবসায়িক তথ্য রাখার আগে নিয়মিত database export/backup-এর ব্যবস্থা করুন।
- Free tiers testing / ছোট শুরু করার জন্য; গুরুত্বপূর্ণ production business-এর জন্য paid hosting/database ও backup বিবেচনা করুন।

## Data কোথায় জমা হবে?

- Local Run: Project folder-এর `portal_local.db`।
- Live Deployment: Neon PostgreSQL database-এ।
- Connection Request ও Complaint public page-এ দেখানো হয় না।
- এই সংস্করণে Admin Dashboard, email/SMS notification, payment gateway বা Admin Tkinter Software integration নেই। এগুলো আলাদা অনুমোদন ও কাজ ছাড়া যুক্ত করা হয়নি।

## Contact Details

DOUR INTERNET
Phone: 01979730813
Address: Bhetulia, Post Office: Tetulia – 9480, Kaliganj, Satkhira, Bangladesh.

## Security Notes

- Production-এ অবশ্যই Render-এর `SECRET_KEY` ও Neon `DATABASE_URL` configure করবেন।
- Database connection string কাউকে পাঠাবেন না এবং GitHub-এ commit করবেন না।
- Live করার আগে একটি test connection request ও complaint জমা দিয়ে Neon database-এ record এসেছে কি না যাচাই করুন।
