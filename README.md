# Mazmun - PDF Qidiruv Tizimi

PDF hujjatlardan ma'lumot qidirish uchun sun'iy intellekt tizimi.

## 🧠 Qanday yondashuv tanlangani haqida

### Gibrid Qidiruv Strategiyasi

Oddiy semantik qidiruv o'rniga **gibrid qidiruv** (Hybrid Search) ishlatildi, chunki:

**1. Faqat Vektor Qidiruv muammosi:**
- Semantik ma'noni tushunadi, lekin aniq so'zlarni o'tkazib yuborishi mumkin
- Masalan: "mehnat shartnomasi" so'rovi "ish shartnomasi" deb qaytarishi mumkin
- Raqamlar, sanalar, maxsus terminlarni to'g'ri topa olmaydi

**2. Gibrid Qidiruv yechimi:**

```
So'rov: "mehnat shartnomasi"
         ↓
   ┌─────────────────┐
   │ 1) Vektor (AI)  │ → Ma'no bo'yicha qidiradi
   │ 2) BM25 (Matn)  │ → Aniq so'zlar bo'yicha qidiradi
   └─────────────────┘
         ↓
   RRF (Natijalarni birlashtirish)
         ↓
   Reranking (Eng mos natijani tanlash)
         ↓
   TOP 10 natija
```

**3. Har bir qismning vazifasi:**
- **Vector Search**: "mehnat shartnomasi" ≈ "ish shartnomasi" ≈ "xodim kelishuvi"
- **BM25**: Aynan "mehnat" va "shartnomasi" so'zlarini qidiradi
- **RRF**: Ikkalasining natijasini birlashtirib, eng yaxshisini tanlaydi
- **Reranker**: Oxirgi nazorat - haqiqatan ham javob to'g'rimi?

## 📊 O'xshashlik foizi qanday hisoblanadi?

### Hisoblash formulasi:

```
1. Vector qidiruv balli: Cosine Similarity
   Ball = (1 - distance) × 100
   Masalan: distance=0.25 → ball=75%

2. BM25 qidiruv balli: Term Frequency
   Ball = BM25_score (normalized)

3. RRF (Reciprocal Rank Fusion):
   RRF_score = Σ (vazn / (60 + rank))
   
4. Reranker balli: Cross-Encoder
   Ball = -10..+10 → 0..100% ga aylantiriladi
```

### Misollar (screenshotlarga asosan):

**So'rov: "mehnat shart nomasi"**
- 1-natija: **76% o'xshash** ← Aniq mos kelgan (aynan "MEHNAT SHARTNOMASI")
- 2-natija: **47% o'xshash** ← Qisman mos (kontekstda "shart" so'zi bor)

**So'rov: "ish haqi"**
- 1-natija: **83% o'xshash** ← Ko'p marta "ish haqi" so'zi
- 2-natija: **51% o'xshash** ← Kamroq mos keladi

**So'rov: "ish haqi qanday hisoblanadi"**
- 1-natija: **62% o'xshash** ← Aniq javob bor
- 2-natija: **61% o'xshash** ← Deyarli bir xil darajada mos

### Ball nima deydi?

- **80-100%**: Juda aniq mos keladi ✅
- **60-79%**: Yaxshi mos keladi ✓
- **40-59%**: Qisman mos keladi ~
- **0-39%**: Kam mos keladi ✗

## 🚀 O'rnatish

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

Server: `http://127.0.0.1:8000/`

## 📋 Qanday ishlaydi?

1. PDF fayl yuklang
2. Tizim avtomatik o'qiydi va tahlil qiladi
3. So'rovingizni yozing
4. Kerakli ma'lumotni toping (sahifa va matn bilan)

## �️ Muammo yuzaga kelsa

**Hujjat "Kutilmoqda" holatida qolsa:**
```bash
python manage.py fix_pending
```

**Qidiruv ishlamasa:**
```bash
python manage.py reindex_all
```

**Xatolik chiqsa:**
```bash
# Kutubxonalarni qayta o'rnatish
pip install -r requirements.txt

# Ma'lumotlar bazasini qayta yaratish
python manage.py makemigrations main
python manage.py migrate
```

## 🎯 Asosiy buyruqlar

```bash
# Serverni ishga tushirish
python manage.py runserver

# Barcha hujjatlarni qayta o'qitish
python manage.py reindex_all

# Pending hujjatlarni tuzatish
python manage.py fix_pending
```

## 📊 Texnologiyalar

- Django 6.1
- ChromaDB (vektor qidiruv)
- BM25 (matn qidiruv)
- Sentence Transformers (AI model)
- PyMuPDF (PDF o'qish)

## 📸 Natijalar (Screenshotlar)

### Hujjatlar ro'yxati
Yuklangan PDF fayllar va ularning holati:

![Hujjatlar](screenshots/documents.png)

### Qidiruv natijalari

![Natija 1](screenshots/search1.png)

![Natija 2](screenshots/search2.png)

![Natija 3](screenshots/search3.png)

![Natija 4](screenshots/search4.png)

### Tizim qaysi holatlarda yaxshi ishlaydi?

✅ **Yaxshi ishlaydi:**
- Aniq terminlar: "mehnat shartnomasi", "ish haqi"
- Savollar: "qanday hisoblanadi?", "nima uchun?"
- Sinonimlar: "xodim" ≈ "ishchi", "maosh" ≈ "ish haqi"
- Ko'p hujjatli qidiruv: kerakli hujjatni topadi

⚠️ **Yaxshilash mumkin:**
- Juda qisqa so'zlar: "ish", "haq"
- Juda uzun murakkab savollar
- Hujjatda umuman bo'lmagan ma'lumot

---

**Muallif:** Saidjon
