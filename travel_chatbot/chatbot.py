import json
import pickle
import random
import re

from rapidfuzz import process

from nlp import preprocess

from database import (
    get_all_packages,
    get_package_by_name,
    get_all_destinations,
    save_booking,
    get_bookings,
    cancel_booking,
    recommend_packages
)

from api_services import (
    get_weather,
    convert_currency,
    get_travel_tip,
    get_map_link
)

from context import (
    set_context,
    get_context
)

from learning import (
    get_learned_response
)


class ChatBot:

    def __init__(self):

        self.model = pickle.load(
            open("models/model.pkl", "rb")
        )

        self.vectorizer = pickle.load(
            open("models/vectorizer.pkl", "rb")
        )

        with open("intents.json", "r", encoding="utf-8") as file:

            self.intents = json.load(file)

        self.happy_words = [
            "happy",
            "great",
            "awesome"
        ]

        self.sad_words = [
            "sad",
            "upset",
            "bad"
        ]

    # =========================
    # NLP INTENT
    # =========================

    def predict_intent(self, user_input):

        cleaned = preprocess(user_input)

        X = self.vectorizer.transform([cleaned])

        prediction = self.model.predict(X)[0]

        probability = max(
            self.model.predict_proba(X)[0]
        )

        return prediction, probability

    # =========================
    # EMOTION
    # =========================

    def detect_emotion(self, text):

        text = text.lower()

        if any(word in text for word in self.happy_words):

            return "happy"

        if any(word in text for word in self.sad_words):

            return "sad"

        return "neutral"

    # =========================
    # DESTINATION SEARCH
    # =========================

    def find_destination(self, user_input):

        destinations = get_all_destinations()

        match = process.extractOne(
            user_input,
            destinations,
            score_cutoff=70
        )

        if match:

            return match[0]

        return None

    # =========================
    # MAIN AI ENGINE
    # =========================

    def get_response(self, user_input):

        if not user_input:

            return "I didn't hear anything."

        # Save last search
        set_context("last_search", user_input)

        # Emotion detection
        emotion = self.detect_emotion(user_input)

        if emotion == "happy":

            return "I'm glad to hear that 😊"

        elif emotion == "sad":

            return "I'm sorry to hear that 😔"

        # Learned responses
        learned = get_learned_response(user_input)

        if learned:

            return learned

        # =========================
        # DESTINATION SEARCH
        # =========================

        destination = self.find_destination(
            user_input
        )

        if destination:

            set_context(
                "favorite_destination",
                destination
            )

            result = get_package_by_name(
                destination
            )

            if result:

                name, category, price, desc = result

                return (
                    f"🌴 {name}\n\n"
                    f"📌 Category: {category}\n"
                    f"💰 Price: ${price}\n"
                    f"📖 {desc}\n\n"
                    f"To book:\n"
                    f"book {name} YourName"
                )

        # =========================
        # PREDICT INTENT
        # =========================

        intent, confidence = self.predict_intent(
            user_input
        )

        # =========================
        # WEATHER
        # =========================

        if "weather" in user_input.lower():

            words = user_input.split()

            city = words[-1]

            return get_weather(city)

        # =========================
        # CURRENCY
        # =========================

        if "convert" in user_input.lower():

            pattern = r'(\d+)\s+([A-Za-z]+)\s+to\s+([A-Za-z]+)'

            match = re.search(
                pattern,
                user_input
            )

            if match:

                amount = float(match.group(1))

                from_currency = match.group(2).upper()

                to_currency = match.group(3).upper()

                return convert_currency(
                    amount,
                    from_currency,
                    to_currency
                )

            return (
                "Example:\n"
                "convert 100 USD to LKR"
            )

        # =========================
        # TRAVEL TIPS
        # =========================

        if intent == "travel_tip":

            return get_travel_tip()

        # =========================
        # GOOGLE MAPS
        # =========================

        if "map" in user_input.lower():

            destination = self.find_destination(
                user_input
            )

            if destination:

                return get_map_link(destination)

            return (
                "Please mention destination.\n"
                "Example:\n"
                "map Bali"
            )

        # =========================
        # SHOW PACKAGES
        # =========================

        if intent == "packages":

            packages = get_all_packages()

            response = "🌍 Available Packages:\n\n"

            for p in packages:

                response += (
                    f"✈️ {p[0]} | "
                    f"{p[1]} | "
                    f"${p[2]}\n"
                )

            return response

        # =========================
        # BOOKING
        # =========================

        if user_input.lower().startswith(
                "book"):

            parts = user_input.split()

            if len(parts) >= 3:

                destination = parts[1]

                customer_name = " ".join(parts[2:])

                package = get_package_by_name(
                    destination
                )

                if package:

                    name, category, price, desc = package

                    save_booking(
                        customer_name,
                        name,
                        price
                    )

                    set_context(
                        "customer_name",
                        customer_name
                    )

                    return (
                        f"✅ Booking Successful!\n\n"
                        f"👤 Customer: {customer_name}\n"
                        f"🌍 Destination: {name}\n"
                        f"💰 Price: ${price}"
                    )

            return (
                "Usage:\n"
                "book Bali John"
            )

        # =========================
        # HISTORY
        # =========================

        if user_input.lower().startswith(
                "history"):

            parts = user_input.split()

            if len(parts) >= 2:

                customer_name = " ".join(parts[1:])

                bookings = get_bookings(
                    customer_name
                )

                if not bookings:

                    return "No bookings found."

                response = (
                    "📋 Booking History:\n\n"
                )

                for booking in bookings:

                    response += (
                        f"🌍 {booking[0]} | "
                        f"${booking[1]} | "
                        f"{booking[2]}\n"
                    )

                return response

            return "Usage:\nhistory John"

        # =========================
        # CANCEL
        # =========================

        if user_input.lower().startswith(
                "cancel"):

            parts = user_input.split()

            if len(parts) >= 3:

                customer_name = parts[1]

                destination = parts[2]

                cancel_booking(
                    customer_name,
                    destination
                )

                return (
                    f"❌ Booking cancelled for "
                    f"{destination}"
                )

            return (
                "Usage:\n"
                "cancel John Bali"
            )

        # =========================
        # RECOMMENDATIONS
        # =========================

        if intent == "recommendation":

            text = user_input.lower()

            category = None

            max_price = None

            if "cheap" in text or "budget" in text:

                max_price = 600

            if "luxury" in text:

                category = "Luxury"

            if "beach" in text:

                category = "Beach"

            recommendations = recommend_packages(
                category,
                max_price
            )

            if not recommendations:

                return "No recommendations found."

            response = (
                "🤖 Personalized Recommendations:\n\n"
            )

            for r in recommendations:

                response += (
                    f"🌍 {r[0]} | "
                    f"{r[1]} | "
                    f"${r[2]}\n"
                )

            return response

        # =========================
        # NORMAL RESPONSES
        # =========================

        for item in self.intents["intents"]:

            if item["tag"] == intent:

                return random.choice(
                    item["responses"]
                )

        # =========================
        # PERSONALIZED MEMORY
        # =========================

        favorite = get_context(
            "favorite_destination"
        )

        if favorite:

            return (
                f"You seem interested in "
                f"{favorite} 🌍"
            )

        return (
            "Sorry, I didn't understand that.\n"
            "Try asking about weather, "
            "maps, travel tips, "
            "packages, or bookings."
        )