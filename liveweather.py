import speech_recognition as sr
import requests
import tkinter as tk
from tkinter import messagebox
import pyttsx3
import threading

API_KEY = "a8797616fb7695d579a024661278a92e"

def speak(text):
    def run_tts(t):
        engine = pyttsx3.init()
        engine.setProperty('rate', 175)
        engine.setProperty('volume', 1)
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[1].id)  # change index if needed
        engine.say(t)
        engine.runAndWait()
        engine.stop()
    threading.Thread(target=run_tts, args=(text,), daemon=True).start()

# Function to get weather data
def get_weather(city):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url, timeout=5)
        return response.json()
    except:
        return None

# Outfit recommendation using rule-based logic
def recommend_outfit(temp, weather):
    weather = weather.lower()
    if "rain" in weather:
        return "Carry an umbrella ☔ and wear a raincoat."
    elif temp < 10:
        return "Wear a heavy jacket 🧥."
    elif 10 <= temp < 20:
        return "Wear a light sweater 🧶."
    elif "clear" in weather:
        return "Wear sunglasses 🕶️ and light clothes."
    else:
        return "Dress comfortably."

# Get city name from microphone
def get_city_from_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        status_label.config(text="🎤 Listening...")
        root.update()
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            city = recognizer.recognize_google(audio)
            status_label.config(text=f"Detected City: {city}")
            return city
        except sr.WaitTimeoutError:
            messagebox.showerror("Error", "No voice detected. Please speak again.")
        except sr.UnknownValueError:
            messagebox.showerror("Error", "Sorry, I could not understand your voice.")
        except sr.RequestError:
            messagebox.showerror("Error", "Speech Recognition service unavailable.")
        return None

# Main function to fetch and display weather
def show_weather():
    city = get_city_from_voice()
    if city:
        data = get_weather(city)
        if not data:
            messagebox.showerror("Error", "Network issue or API not responding.")
            return
        if data.get("main"):
            temp = data["main"]["temp"]
            weather = data["weather"][0]["description"]
            recommendation = recommend_outfit(temp, weather)
            output = f"🌍 City: {city}\n🌡 Temp: {temp}°C\n☁ Weather: {weather}\n👕 Outfit: {recommendation}"
            output_label.config(text=output)
            speak(f"The temperature in {city} is {temp} degree Celsius with {weather}. {recommendation}")
        else:
            messagebox.showerror("Error", "City not found.")

# Tkinter UI
root = tk.Tk()
root.title("Live Weather Notifier Using AI")
root.geometry("420x320")
root.resizable(False, False)

status_label = tk.Label(root, text="Click the button and say a city name", font=("Arial", 12))
status_label.pack(pady=10)

btn = tk.Button(root, text="🎤 Get Weather", command=show_weather,
                font=("Arial", 14), bg="lightblue", activebackground="deepskyblue")
btn.pack(pady=10)

output_label = tk.Label(root, text="", font=("Arial", 12), justify="left")
output_label.pack(pady=10)

root.mainloop()
