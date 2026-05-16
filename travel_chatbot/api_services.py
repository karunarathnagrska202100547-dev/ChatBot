import requests

# =========================
# WEATHER API
# =========================

API_KEY = "7f9eb7ecbd5fafa464332cc7bbd4bff8"


def get_weather(city):

    try:

        url = (
            f"https://api.openweathermap.org/data/2.5/weather?"
            f"q={city}&appid={API_KEY}&units=metric"
        )

        response = requests.get(url)

        data = response.json()

        if data["cod"] != 200:

            return "Weather data not found."

        weather = data["weather"][0]["description"]

        temperature = data["main"]["temp"]

        humidity = data["main"]["humidity"]

        return (
            f"🌤 Weather in {city}\n\n"
            f"🌡 Temperature: {temperature}°C\n"
            f"☁ Condition: {weather}\n"
            f"💧 Humidity: {humidity}%"
        )

    except Exception as e:

        return f"Weather Error: {str(e)}"


# =========================
# CURRENCY CONVERTER
# =========================

def convert_currency(amount, from_currency, to_currency):

    try:

        url = (
            f"https://api.exchangerate.host/convert?"
            f"from={from_currency}"
            f"&to={to_currency}"
            f"&amount={amount}"
        )

        response = requests.get(url)

        data = response.json()

        result = data["result"]

        return (
            f"💱 Currency Conversion\n\n"
            f"{amount} {from_currency} = "
            f"{round(result, 2)} {to_currency}"
        )

    except Exception as e:

        return f"Currency Error: {str(e)}"


# =========================
# TRAVEL TIPS
# =========================

def get_travel_tip():

    tips = [

        "Always keep digital copies of your passport.",

        "Carry local currency when traveling abroad.",

        "Travel insurance is highly recommended.",

        "Keep emergency contacts saved offline.",

        "Arrive at the airport at least 2 hours early.",

        "Always check weather conditions before travel."
    ]

    import random

    return (
        "✈️ Travel Tip\n\n"
        f"{random.choice(tips)}"
    )


# =========================
# GOOGLE MAPS LINK
# =========================

def get_map_link(destination):

    query = destination.replace(" ", "+")

    return (
        f"🗺 Google Maps Link:\n\n"
        f"https://www.google.com/maps/search/{query}"
    )