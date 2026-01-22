from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def make_row_keyboard(items: list[str]) -> ReplyKeyboardMarkup:
    row = [KeyboardButton(text=item) for item in items]
    return ReplyKeyboardMarkup(keyboard=[row], resize_keyboard=True)
yes_or_no = ["Да", "Нет"]
language_dict = {"weather_right_now": ["Погода сейчас", "Weather right now"],
                 "precipitation": ["Осадки", "Precipitation"], "temperature": ["Температура", "Temperature"],
                 "wind": ["Ветер", "Wind"], "pressure": ["Давление", "Pressure"], "humidity": ["Влажность", "Humidity"]}
keyboard_ru = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=language_dict["weather_right_now"][0]),
                                             KeyboardButton(text=language_dict["precipitation"][0])],
                                            [KeyboardButton(text=language_dict["temperature"][0]),
                                             KeyboardButton(text=language_dict["wind"][0])],
                                            [KeyboardButton(text=language_dict["pressure"][0]),
                                             KeyboardButton(text=language_dict["humidity"][0])],
                                            [KeyboardButton(text="Вернуться назад")]], resize_keyboard=True)
keyboard_loc = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Отправить местоположение", request_location=True)],
              [KeyboardButton(text="Вернуться назад")]], resize_keyboard=True)
Keyboard_backbutton = ["Вернуться назад"]
available_weather_locations = ["Погода рядом со мной", "Погода в определенном городе"]