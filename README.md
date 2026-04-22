# 🎯 AI-Powered Teacher Face Recognition Attendance System

## 📌 Project Overview

This project is an **AI-based  Teacher Face Recognition Attendance System** that automates attendance marking using facial recognition technology. It uses **DeepFace and FaceNet models** to identify students/employees in real-time through a webcam or uploaded images.

The system is built using **Streamlit** for the user interface and provides an intelligent, fast, and contactless attendance solution.

---

## 🚀 Features

* 📷 Real-time face recognition using webcam
* 🧠 AI models: DeepFace + FaceNet
* 🧾 Automatic attendance marking system
* 🌐 Interactive Streamlit web interface
* 📊 Attendance record generation
* ⚡ Fast and accurate face matching
* 👨‍🏫 Can be used for classrooms or office environments

---

## 🧠 How It Works

1. System captures live video or image
2. Face is detected using AI models
3. Face is compared with stored database
4. If match found → attendance is marked
5. Data is saved in attendance records

---

## 🛠️ Technologies Used

* Python 🐍
* Streamlit 🌐
* DeepFace 🤖
* FaceNet 🧠
* OpenCV 📷
* NumPy
* Pandas 📊

---

## 📂 Project Structure

face-attendance-system/

├── app.py
├── attendance.csv
├── requirements.txt
├── dataset/ (registered faces)
├── models/ (FaceNet/DeepFace models)
├── README.md
└── assets/ (UI screenshots)

---

## 🚀 How to Run the Project

### 1. Clone the repository

```bash id="face1"
git clone https://github.com/your-username/face-attendance-system.git
```

---

### 2. Move to project folder

```bash id="face2"
cd face-attendance-system
```

---

### 3. Install dependencies

```bash id="face3"
pip install -r requirements.txt
```

---

### 4. Run Streamlit app

```bash id="face4"
streamlit run app.py
```

---

## 📊 Output

* Recognized face → Attendance marked
* Unknown face → Rejected or ignored
* Attendance saved in CSV file

---

## 📸 UI Preview

(Add your screenshot here)

```md id="faceui"
![Dashboard](assets/dashboard.png)
```

---

## 🎯 Future Improvements

* 🎥 Add live CCTV integration
* ☁️ Cloud database storage
* 🔐 Add login system for security
* 📱 Mobile app version
* 📊 Admin dashboard for analytics

---

## 👨‍💻 Author

Muhammad Saeed Ahmed
BS Computer Science | AI & Computer Vision Enthusiast

---

## ⭐ Support

If you like this project, please give it a ⭐ on GitHub.
