# 🎭 Emotion-Based Movie Recommendation System

An AI-powered web application that detects a user's facial emotion through a webcam and recommends movies based on their current mood.

## 📌 Project Overview

The **Emotion-Based Movie Recommendation System** combines facial emotion recognition with movie recommendation to provide personalized movie suggestions.

The system captures an image from the user's webcam, detects the face, identifies the dominant emotion using **DeepFace**, maps the detected emotion to suitable movie genres, and retrieves movie recommendations from the **TMDB API**.

## 🚀 Features

* 🎥 Real-time webcam access
* 🙂 Facial emotion detection
* 🤖 AI-based emotion recognition using DeepFace
* 👤 Face detection using MTCNN
* 🎬 Emotion-based movie recommendations
* 🌐 Movie data retrieved from TMDB
* 🌍 Multiple movie language options
* ⭐ Movie ratings and release dates
* 🖼️ Movie posters
* 🔗 Direct links to TMDB movie pages
* 📱 Responsive web interface
* 🚫 Adult-content filtering

## 🧠 How It Works

```text
User Webcam
     ↓
Capture Image
     ↓
Face Detection
     ↓
Face Cropping
     ↓
DeepFace Emotion Analysis
     ↓
Dominant Emotion
     ↓
Emotion → Movie Genre Mapping
     ↓
TMDB API
     ↓
Movie Recommendations
     ↓
Display Movies
```

## 🎭 Emotion-to-Genre Mapping

| Emotion      | Recommended Genres         |
| ------------ | -------------------------- |
| 😊 Happy     | Comedy, Music              |
| 😢 Sad       | Drama, Romance             |
| 😡 Angry     | Action, Thriller           |
| 😨 Fearful   | Horror, Thriller           |
| 😲 Surprised | Adventure, Science Fiction |
| 😐 Neutral   | Comedy, Adventure          |
| 🤢 Disgusted | Comedy, Drama              |

## 🛠️ Technologies Used

### Backend

* Python
* Flask
* DeepFace
* MTCNN
* OpenCV
* NumPy
* Pillow
* Requests

### Frontend

* HTML5
* CSS3
* JavaScript
* Tailwind CSS

### API

* TMDB API

## 📂 Project Structure

```text
emotion-movie-recommendation/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   └── index.html
│
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/emotion-movie-recommendation.git
```

### 2. Navigate to the project

```bash
cd emotion-movie-recommendation
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/macOS

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## 🔑 TMDB API Configuration

This project requires a TMDB API key.

For security, **do not place your API key directly in `app.py` or commit it to GitHub**.

Set the API key as an environment variable.

### Windows

```cmd
set TMDB_API_KEY=YOUR_TMDB_API_KEY
```

### Linux/macOS

```bash
export TMDB_API_KEY=YOUR_TMDB_API_KEY
```

The application reads the key using:

```python
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
```

## ▶️ Run the Application

Start the Flask application:

```bash
python app.py
```

The application will run at:

```text
http://127.0.0.1:5000
```

Open the URL in your browser and allow camera access.

## 🎯 Usage

1. Open the application in a browser.
2. Allow webcam access.
3. Position your face in front of the camera.
4. Select your preferred movie language.
5. Click **Capture Emotion**.
6. The system detects your dominant emotion.
7. The detected emotion is mapped to suitable movie genres.
8. TMDB provides movie recommendations.
9. The recommended movies are displayed with posters, ratings, release dates, and links.

## 🔒 Privacy

The application processes the captured image for emotion detection through the local Flask application. Images are not intentionally stored as permanent user images.

Only detection results and recommendation information may be logged for debugging purposes.

Do not commit API keys, `.env` files, personal images, or sensitive information to the repository.

## 🔮 Future Enhancements

* 🎯 Improve emotion detection accuracy
* 👥 Support multiple faces
* 🧠 Train a custom emotion recognition model
* 🎬 Personalized recommendation based on viewing history
* ⭐ User rating and feedback system
* 🔐 User authentication
* 📊 Emotion detection history and analytics
* 🎵 Music recommendations based on emotion
* 📱 Mobile-friendly application
* ☁️ Cloud deployment
* 🗣️ Voice-based emotion detection

## 📜 License

This project is developed for educational and academic purposes.

Movie information and images are provided through the TMDB API.

---

## 👨‍💻 Author

**W. Benedict Rejones**

B.Tech – Artificial Intelligence and Data Science

Karunya Institute of Technology and Sciences

GitHub: [benedictrejones31](https://github.com/benedictrejones31)

---

⭐ If you find this project useful, consider giving the repository a star!
