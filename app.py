from flask import Flask, render_template, request, jsonify
import cv2
import base64
import numpy as np
from deepface import DeepFace
from mtcnn import MTCNN
from io import BytesIO
from PIL import Image
import requests
import json
import os
import random

app = Flask(__name__)

# ============================================================
# CONFIGURATION
# ============================================================

# Recommended:
# Set your API key as an environment variable:
# Windows:
# set TMDB_API_KEY=your_api_key
#
# For testing, you can keep your key here.
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"

# Initialize MTCNN
detector = MTCNN()

# ============================================================
# LANGUAGE MAPPING
# ============================================================

language_mapping = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "te": "Telugu",
    "ml": "Malayalam",
    "kn": "Kannada",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
    "ru": "Russian"
}


def get_language_code(language_name):
    """
    Convert language name/code into TMDB language code.
    """

    if not language_name:
        return "en"

    language_name = str(language_name).strip().lower()

    for code, name in language_mapping.items():
        if language_name == code.lower():
            return code

        if language_name == name.lower():
            return code

    return "en"


# ============================================================
# EMOTION → MOVIE GENRE
# ============================================================

emotion_genres = {
    "happy": [35, 10402],       # Comedy, Music
    "sad": [18, 10749],         # Drama, Romance
    "angry": [28, 53],          # Action, Thriller
    "fear": [27, 53],           # Horror, Thriller
    "fearful": [27, 53],        # Horror, Thriller
    "surprise": [12, 878],      # Adventure, Sci-Fi
    "surprised": [12, 878],     # Adventure, Sci-Fi
    "neutral": [35, 12],        # Comedy, Adventure
    "disgust": [35, 18],        # Comedy, Drama
    "disgusted": [35, 18]       # Comedy, Drama
}


# ============================================================
# BANNED MOVIE KEYWORDS
# ============================================================

banned_keywords = [
    "Heavenly Touch",
    "Pleasure",
    "The Gigolo",
    "Japanese Mom",
    "Tatsulok: Tatlo Magkasalo"
]


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")


# ============================================================
# BASE64 → NUMPY IMAGE
# ============================================================

def base64_to_image(base64_string):
    """
    Convert a Base64 image received from frontend
    into a NumPy RGB image.
    """

    try:
        if "," in base64_string:
            base64_string = base64_string.split(",", 1)[1]

        image_data = base64.b64decode(base64_string)

        image = Image.open(BytesIO(image_data))

        # Always convert to RGB
        image = image.convert("RGB")

        return np.array(image)

    except Exception as e:
        print(f"Error decoding image: {e}")
        return None


# ============================================================
# GET MOVIE RECOMMENDATIONS
# ============================================================

def get_movie_recommendations(emotion, language="en"):
    """
    Recommend movies based on detected emotion.
    """

    emotion = emotion.lower().strip()

    genres = emotion_genres.get(
        emotion,
        [35]  # Default = Comedy
    )

    # Randomly select one genre from the emotion's genres
    selected_genre = random.choice(genres)

    params = {
        "api_key": TMDB_API_KEY,
        "language": language,
        "with_genres": selected_genre,
        "sort_by": "popularity.desc",
        "include_adult": "false",
        "include_video": "false",
        "page": random.randint(1, 3)
    }

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/discover/movie",
            params=params,
            timeout=10
        )

        response.raise_for_status()

        movies = response.json().get("results", [])

        # Remove movies without posters/titles
        movies = [
            movie for movie in movies
            if movie.get("title")
            and movie.get("poster_path")
        ]

        # Remove banned titles
        filtered_movies = []

        for movie in movies:

            title = movie.get("title", "")

            is_banned = any(
                banned.lower() in title.lower()
                for banned in banned_keywords
            )

            if is_banned:
                continue

            filtered_movies.append({
                "title": title,
                "poster": (
                    f"{TMDB_IMAGE_URL}{movie['poster_path']}"
                    if movie.get("poster_path")
                    else None
                ),
                "link": (
                    f"https://www.themoviedb.org/movie/"
                    f"{movie.get('id')}"
                ),
                "overview": movie.get("overview", ""),
                "rating": movie.get("vote_average", 0),
                "release_date": movie.get("release_date", "")
            })

            if len(filtered_movies) >= 3:
                break

        return filtered_movies

    except requests.exceptions.RequestException as e:
        print(f"TMDB API error: {e}")
        return []

    except Exception as e:
        print(f"Movie recommendation error: {e}")
        return []


# ============================================================
# EMOTION DETECTION
# ============================================================

@app.route("/detect_emotion", methods=["POST"])
def detect_emotion():

    try:

        # ----------------------------------------------------
        # GET REQUEST DATA
        # ----------------------------------------------------

        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "No JSON data received"
            }), 400

        image_base64 = data.get("image")
        language = data.get("language", "en")

        if not image_base64:
            return jsonify({
                "error": "No image data provided"
            }), 400

        # ----------------------------------------------------
        # CONVERT IMAGE
        # ----------------------------------------------------

        image_np = base64_to_image(image_base64)

        if image_np is None:
            return jsonify({
                "error": "Invalid image data"
            }), 400

        # ----------------------------------------------------
        # FACE DETECTION
        # ----------------------------------------------------

        detections = detector.detect_faces(image_np)

        if not detections:

            return jsonify({
                "emotion": "No face detected",
                "recommendations": {
                    "movies": []
                },
                "message": (
                    "Please position your face clearly "
                    "in front of the camera."
                )
            }), 200

        # ----------------------------------------------------
        # SELECT LARGEST FACE
        # ----------------------------------------------------

        def face_area(face):
            box = face.get("box", [0, 0, 0, 0])
            return max(0, box[2]) * max(0, box[3])

        detection = max(
            detections,
            key=face_area
        )

        x, y, width, height = map(
            int,
            detection.get(
                "box",
                [0, 0, 0, 0]
            )
        )

        # ----------------------------------------------------
        # FIX NEGATIVE MTCNN COORDINATES
        # ----------------------------------------------------

        x = max(0, x)
        y = max(0, y)

        x_end = min(
            x + width,
            image_np.shape[1]
        )

        y_end = min(
            y + height,
            image_np.shape[0]
        )

        if x >= x_end or y >= y_end:

            return jsonify({
                "error": "Invalid face coordinates"
            }), 400

        face = image_np[
            y:y_end,
            x:x_end
        ]

        if face.size == 0:

            return jsonify({
                "error": "No valid face region found"
            }), 400

        # ----------------------------------------------------
        # EMOTION ANALYSIS
        # ----------------------------------------------------

        result = DeepFace.analyze(
            img_path=face,
            actions=["emotion"],
            enforce_detection=False,
            detector_backend="skip"
        )

        # DeepFace may return a list
        if isinstance(result, list):
            if not result:
                return jsonify({
                    "error": "Emotion could not be detected"
                }), 500

            result = result[0]

        # ----------------------------------------------------
        # GET DOMINANT EMOTION
        # ----------------------------------------------------

        dominant_emotion = result.get(
            "dominant_emotion",
            "neutral"
        )

        emotion_scores = result.get(
            "emotion",
            {}
        )

        # ----------------------------------------------------
        # LANGUAGE
        # ----------------------------------------------------

        language_code = get_language_code(
            language
        )

        # ----------------------------------------------------
        # MOVIE RECOMMENDATIONS
        # ----------------------------------------------------

        movies = get_movie_recommendations(
            dominant_emotion,
            language_code
        )

        # ----------------------------------------------------
        # RESPONSE
        # ----------------------------------------------------

        recommendations = {
            "movies": movies
        }

        response_data = {
            "emotion": dominant_emotion.capitalize(),
            "emotion_scores": emotion_scores,
            "recommendations": recommendations
        }

        # ----------------------------------------------------
        # LOGGING
        # ----------------------------------------------------

        log_data = {
            "dominant_emotion": dominant_emotion,
            "emotion_scores": emotion_scores,
            "recommendations": recommendations
        }

        log_file_path = os.path.join(
            os.getcwd(),
            "emotion_detection_log.json"
        )

        try:
            with open(
                log_file_path,
                "a",
                encoding="utf-8"
            ) as log_file:

                json.dump(
                    log_data,
                    log_file,
                    ensure_ascii=False
                )

                log_file.write("\n")

        except Exception as log_error:
            print(
                f"Logging error: {log_error}"
            )

        return jsonify(response_data), 200

    # --------------------------------------------------------
    # ERROR HANDLING
    # --------------------------------------------------------

    except Exception as e:

        print(
            f"Error processing emotion detection: {e}"
        )

        return jsonify({
            "error": (
                "Failed to process image "
                "for emotion detection"
            )
        }), 500


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )