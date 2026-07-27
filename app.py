from flask import Flask, render_template, request, redirect, url_for, jsonify
import base64
import cv2
import numpy as np

app = Flask(__name__)


# ================= LOGIN =================

USER_DATA = {
    "feelplay": "music"
}


@app.route("/")
def login():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login_check():
    username = request.form.get("username")
    password = request.form.get("password")

    if username in USER_DATA and USER_DATA[username] == password:
        return redirect(url_for("home"))

    return render_template(
        "login.html",
        error="Invalid Username or Password"
    )


# ================= HOME =================

@app.route("/home")
def home():
    return render_template("home.html")


# ================= MOOD =================

@app.route("/mood")
def mood():
    mood_type = request.args.get("type")
    return render_template(
        "mood.html",
        mood_type=mood_type
    )


# ================= PLAYLISTS =================

MOOD_LINKS = {
    "happy":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DXdPec7aLTmlC",

    "sad":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DX7qK8ma5wgG1",

    "angry":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DX1tyCD9QhIWF",

    "party":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DX0BcQWzuB7ZO",

    "romantic":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DWYcDQ1hSjOpY",

    "surprise":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DX0BcQWzuB7ZO",

    "shock":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DX0BcQWzuB7ZO",

    "fear":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DWYcDQ1hSjOpY",

    "disgust":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DWYcDQ1hSjOpY",

    "neutral":
        "https://open.spotify.com/embed/playlist/37i9dQZF1DWYcDQ1hSjOpY"
}


# ================= TEXT + EMOJI =================

@app.route("/playlist", methods=["POST"])
def playlist():

    user_input = request.form.get("mood", "")
    text_input = user_input.lower()

    happy = ["😊", "😄", "😁", "😃", "🙂", "🥰", "😍"]
    sad = ["😢", "😭", "😞", "😔"]
    angry = ["😡", "😠", "🤬"]
    party = ["🎉", "🥳", "🔥"]
    romantic = ["❤️", "💕", "😘"]
    surprise = ["😲", "😮", "😳", "😱"]
    shock = ["🤯", "🙀", "🫢"]

    mood = "neutral"

    # Emoji detection
    if any(e in user_input for e in happy):
        mood = "happy"

    elif any(e in user_input for e in sad):
        mood = "sad"

    elif any(e in user_input for e in angry):
        mood = "angry"

    elif any(e in user_input for e in party):
        mood = "party"

    elif any(e in user_input for e in romantic):
        mood = "romantic"

    elif any(e in user_input for e in surprise):
        mood = "surprise"

    elif any(e in user_input for e in shock):
        mood = "shock"

    # Text detection
    elif "happy" in text_input:
        mood = "happy"

    elif "sad" in text_input:
        mood = "sad"

    elif "angry" in text_input:
        mood = "angry"

    elif "party" in text_input:
        mood = "party"

    elif "love" in text_input or "romantic" in text_input:
        mood = "romantic"

    elif "surprise" in text_input:
        mood = "surprise"

    elif "shock" in text_input:
        mood = "shock"

    return render_template(
        "playlist.html",
        link=MOOD_LINKS.get(mood, MOOD_LINKS["neutral"]),
        mood=mood
    )


# ================= WEBCAM EMOTION DETECTION =================

@app.route("/webcam_detect", methods=["POST"])
def webcam_detect():

    try:
        # Get JSON sent from mood.html
        data = request.get_json(silent=True)

        if not data or "image" not in data:
            return jsonify({
                "error": "No webcam image received."
            }), 400

        image_data = data["image"]

        # Example:
        # data:image/jpeg;base64,/9j/4AAQ...
        if "," not in image_data:
            return jsonify({
                "error": "Invalid image data."
            }), 400

        # Remove data:image/jpeg;base64,
        encoded_image = image_data.split(",", 1)[1]

        # Decode Base64
        image_bytes = base64.b64decode(encoded_image)

        np_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        frame = cv2.imdecode(
            np_array,
            cv2.IMREAD_COLOR
        )

        if frame is None:
            return jsonify({
                "error": "Could not decode webcam image."
            }), 400


        # Import your FER detection function
        from emotion_model import detect_emotion

        # IMPORTANT:
        # We send the browser frame to the model.
        mood = detect_emotion(frame)

        if not mood:
            mood = "neutral"

        mood = str(mood).lower()

        print("Detected emotion:", mood)


        # Make sure the emotion has a playlist
        if mood not in MOOD_LINKS:
            mood = "neutral"


        # Send URL back to JavaScript
        return jsonify({
            "emotion": mood,
            "redirect": url_for(
                "webcam_result",
                mood=mood
            )
        })


    except Exception as e:

        print("Webcam detection error:", e)

        return jsonify({
            "error": "Emotion detection failed: " + str(e)
        }), 500


# ================= WEBCAM RESULT =================

@app.route("/webcam_result/<mood>")
def webcam_result(mood):

    mood = mood.lower()

    if mood not in MOOD_LINKS:
        mood = "neutral"

    return render_template(
        "playlist.html",
        link=MOOD_LINKS[mood],
        mood=mood
    )


# ================= RUN LOCALLY =================

if __name__ == "__main__":
    app.run(
        debug=True,
        use_reloader=False
    )