# 🏆 College Clan Allocation & Search Portal (कॉलेज क्लैन पोर्टल)

एक आधुनिक और सुसज्जित **Streamlit Web Application** जो पूरे कॉलेज के विद्यार्थियों को **4 Clans में समान रूप से (Equally & Stratified by Department)** विभाजित करता है, और छात्रों को अपना **Enrollment Number** डालकर अपना क्लैन देखने की सुविधा देता है।

---

## 🌟 मुख्य विशेषताएं (Key Features)

1. **🔍 Check My Clan (छात्र पोर्टल)**:
   - छात्र अपना **Enrollment / Roll Number** इनपुट करते हैं।
   - उन्हें उनका आवंटित **Clan** (अग्नि/Phoenix, जल/Poseidon, पृथ्वी/Titans, वायु/Valiant या आपके द्वारा दिए गए नाम) भव्य कार्ड और बैलून एनिमेशन के साथ दिखता है।
   - छात्र के साथ उसी डिपार्टमेंट के अन्य क्लैन साथियों की सूची भी दिखाई जाती है।

2. **⚖️ Equal Clan Allocator (Excel अपलोड और संतुलित विभाजन)**:
   - अपनी कॉलेज की एक्सेल शीट (`.xlsx`, `.xls` या `.csv`) अपलोड करें।
   - **Stratified Balanced Algorithm**: यह एल्गोरिथम सुनिश्चित करता है कि **हर एक डिपार्टमेंट (CSE, ME, ECE, Civil, आदि)** के विद्यार्थी चारों क्लैन्स में बराबर-बराबर विभाजित हों ताकि किसी भी क्लैन में किसी एक डिपार्टमेंट का असंतुलन न हो।
   - 4 Clans के नाम अपनी इच्छानुसार बदल सकते हैं।
   - परिणामी एक्सेल शीट को एक क्लिक में डाउनलोड (`.xlsx`) करें।
   - इसे तुरंत लाइव सर्च डेटाबेस के रूप में सेव करें।

3. **📊 Clan Directory & Analytics**:
   - सभी क्लैन्स और डिपार्टमेंट्स का क्रॉस-टैब एनालिसिस और बार चार्ट।
   - डिपार्टमेंट, क्लैन और नाम के आधार पर सर्च और फिल्टर।

---

## 🚀 कैसे चलाएं (How to Run)

### 1. वर्चुअल एनवायरनमेंट एक्टिवेट करें:
```bash
source .venv/bin/activate
```

### 2. Streamlit ऐप स्टार्ट करें:
```bash
streamlit run app.py
```
या सीधे:
```bash
.venv/bin/streamlit run app.py
```

ब्राउज़र में **http://localhost:8501** अपने आप खुल जाएगा।

Admin login: **http://localhost:8501/admin-login** (direct URL; it is not shown in the student navigation).

Before the first admin login, run `python3 setup_admin.py` in this folder and enter a new password of at least 9 characters. The previous bundled admin password is disabled. Run the same command to reset the credentials later. Keep `data/admin_config.json` private; it is excluded from Git.

Students see their clan in a popup after searching. The **Vote for your clan** button uses `https://haveapick.com/` until an admin changes it in **Admin Login → Vote Link**. The saved link is stored locally in `data/site_config.json` and is excluded from Git.

---

## 📁 फ़ाइल संरचना (Project Structure)

```
vihangam/
├── app.py                      # मुख्य Streamlit वेब ऐप्लिकेशन
├── allocator.py                # 4 Clans संतुलित विभाजन लॉजिक और डेटा जेनेरेटर
├── requirements.txt            # Python डिपेंडेंसी
├── data/
│   ├── college_clans.csv       # सक्रिय लाइव डेटाबेस
│   └── college_clans_sample.xlsx # 120 छात्रों का डेमो एक्सेल
└── README.md                   # गाइड और डॉक्यूमेंटेशन
```

---

## 📋 एक्सेल शीट का प्रारूप (Excel Format)

आपकी एक्सेल शीट में मुख्य रूप से ये 3 कॉलम होने चाहिए (कॉलम का नाम कुछ भी हो सकता है, ऐप में मैपिंग का विकल्प है):
1. **Enrollment No / Roll No** (उदा. `0101CS231001`)
2. **Student Name** (उदा. `Aarav Sharma`)
3. **Department / Branch** (उदा. `Computer Science`, `Mechanical`, आदि)
4. *(वैकल्पिक)* **Year / Semester**
