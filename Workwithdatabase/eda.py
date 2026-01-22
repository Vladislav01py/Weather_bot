from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, ReplyKeyboardRemove
from geopy.adapters import AioHTTPAdapter
from geopy.geocoders import Nominatim
from keyboards.keyboard import make_row_keyboard, keyboard_loc, yes_or_no, Keyboard_backbutton, available_weather_locations
from keyboards.keyboard import keyboard_ru as kb
import aiohttp
from bs4 import BeautifulSoup

router = Router()



# letter s for get states and for next steps for buttom "Назад"
class Weatherstates(StatesGroup):  # states for future scenaries
    choosing_location = State()  # state for weather nearly or in something other city or town (not gather, type gather doesnt work)
    choosing_city = State()  # state for pick some cities
    weather_coordinates = State()  # state for user coordinates
    weather_characteristic = State()  # state for finally characteristic
    change_location = State()


@router.message(StateFilter(None), Command("ru"))  # start command
async def cmd_weather(message: Message, state: FSMContext):
    await state.update_data(back_button=[])
    await message.answer(
        text=f"Выберите погоду:рядом с вами или в определенном городе",
        reply_markup=make_row_keyboard(available_weather_locations))
    # set state user chooses in what location weather he need
    await state.set_state(Weatherstates.choosing_location)


@router.message(Weatherstates.choosing_location, F.text == "Погода в определенном городе")  # right branch
async def choice_location_in_some_city(message: Message, state: FSMContext):
    s = await state.get_data()
    if (await state.get_state()) not in s["back_button"]:
        s["back_button"].append(await state.get_state())
    await message.answer(text=f"Спасибо. Теперь, пожалуйста, напишите название города",
                         reply_markup=make_row_keyboard(Keyboard_backbutton))
    await state.set_state(Weatherstates.choosing_city)
    x = await state.get_data()
    x["back_button"].append(await state.get_state())


@router.message(Weatherstates.choosing_location, F.text == "Погода рядом со мной")  # left branch
async def choice_location_nearly(message: Message, state: FSMContext):
    s = await state.get_data()
    if (await state.get_state()) not in s["back_button"]:
        s["back_button"].append(await state.get_state())
    await message.answer(text=f"Спасибо. Теперь, пожалуйста, отправьте свои координаты.",
                         reply_markup=keyboard_loc
                         )
    await state.set_state(Weatherstates.weather_coordinates)


@router.message(Weatherstates.weather_coordinates, F.location)  # checking coordinates if its true
async def Loading_in_progress(message, state: FSMContext):
    x = message.location
    coordinates = f"{x.latitude}, {x.longitude}"
    delivery_data = await for_coordinates(coordinates)
    await message.answer(text=f"Вы хотите узнать погоду по этому адресу: {delivery_data} ?",
                         reply_markup=make_row_keyboard(yes_or_no))
    await state.update_data(cord_user=delivery_data)
    await state.set_state(Weatherstates.change_location)


# next 2 handlers check location for user
@router.message(Weatherstates.change_location,
                F.text == "Да")  # using function testforme1 for get dict with values which i extract for load in memory state
async def true_location(message: Message, state: FSMContext):
    location_user = await state.get_data()
    if (await state.get_state()) not in location_user["back_button"]:
        location_user["back_button"].append(await state.get_state())
    technologa = await testforme1(location_user["cord_user"])
    await state.update_data(weather_right_now2=technologa[0])
    await state.update_data(precipitation2=technologa[1])
    await state.update_data(temperature2=technologa[2])
    await state.update_data(wind2=technologa[3])
    await state.update_data(pressure2=technologa[4])
    await state.update_data(humididty2=technologa[5])
    await message.answer(text=f"Обработано, жмите на кнопки.",
                         reply_markup=kb)
    await state.set_state(Weatherstates.weather_characteristic)
    characteristic_user = await state.get_data()
    if (await state.get_state()) not in location_user["back_button"]:
        location_user["back_button"].append(await state.get_state())


@router.message(Weatherstates.change_location,
                F.text == "Нет")  # if  F.text == "Нет" then (Weatherstates.weather_coordinates) states again
async def send_location(message: Message, state: FSMContext):
    await message.answer(text="Отправьте заново координаты",
                         reply_markup=keyboard_loc
                         )
    await state.set_state(Weatherstates.weather_coordinates)


@router.message(Weatherstates.choosing_city, F.text != "Вернуться назад")  # state for some user city, this state like
async def for_some_city(message: Message, state: FSMContext):
    if message.text != "Вернуться назад":
        x = await testforme1(message.text)
        if x != None:
            await state.update_data(weather_right_now2=x[0])
            await state.update_data(precipitation2=x[1])
            await state.update_data(temperature2=x[2])
            await state.update_data(wind2=x[3])
            await state.update_data(pressure2=x[4])
            await state.update_data(humididty2=x[5])
            await message.answer(
                text=f"Вы выбрали погоду в городе {message.text}.\nПроисходит обработка запроса.",
                reply_markup=kb
            )
            await state.set_state(Weatherstates.weather_characteristic)
            s = await state.get_data()
            if (await state.get_state()) not in s["back_button"]:
                s["back_button"].append(await state.get_state())
            s2 = await state.get_data()
        else:
            await message.reply(text="Введите существующий город")


@router.message(F.text == "Вернуться назад")
async def pick_back(message: Message, state: FSMContext):
    current_state = await state.get_state()
    func_for_back_button = await state.get_data()
    if current_state == 'Weatherstates:weather_characteristic':
        if func_for_back_button["back_button"][-2] == "Weatherstates:change_location":
            func_for_back_button["back_button"].pop()
            await message.answer(text=f"Вернулись к своему местоположению.",
                                 reply_markup=keyboard_loc)
            await state.set_state(Weatherstates.weather_coordinates)
        else:
            await state.set_state(Weatherstates.choosing_city)
            func_for_back_button["back_button"].pop()
            await message.answer(text=f"Напишите название своего города заново или вернитесь в начало",
                                 reply_markup=make_row_keyboard(Keyboard_backbutton))
    elif current_state == 'Weatherstates:weather_coordinates':  # half of code in strings158-162 normal and first part too
        await state.set_state(Weatherstates.choosing_location)
        await message.answer(text=f"Вернулись к выбору локации.",
                             reply_markup=make_row_keyboard(available_weather_locations))
        func_for_back_button["back_button"].pop()
    elif current_state == 'Weatherstates:choosing_city':
        await state.set_state(Weatherstates.choosing_location)
        await message.answer(text=f"Вернулись к выбору локации.",
                             reply_markup=make_row_keyboard(available_weather_locations))
        func_for_back_button["back_button"].pop()

    else:
        await message.answer("Нельзя вернуться назад отсюда")

    # if current_state == Weatherstates.weather_characteristic:
    #
    #     await state.set_state(Weatherstates.choosing_location)
    #     x = await state.get_state()
    #     await message.answer(text=f"Вернулись к своему городу.",
    #                          reply_markup=make_row_keyboard(available_weather_locations))
    # else:
    #     await message.answer("Нельзя вернуться назад отсюда")


# 6 handlers after this comm its buttons which user press in his outline keyboard
@router.message(Weatherstates.weather_characteristic, F.text == "Погода сейчас")
async def weather_right_now(message: Message, state: FSMContext):
    right_now = await state.get_data()
    await message.answer(
        text=f"{right_now['weather_right_now2']}")


@router.message(Weatherstates.weather_characteristic, F.text == "Осадки")
async def weather_right(message: Message, state: FSMContext):
    right_now = await state.get_data()
    await message.answer(
        text=f"{right_now['precipitation2']}")


@router.message(Weatherstates.weather_characteristic, F.text == "Температура")
async def weather_right(message: Message, state: FSMContext):
    right_now = await state.get_data()
    await message.answer(
        text=f"{right_now['temperature2']}")


@router.message(Weatherstates.weather_characteristic, F.text == "Ветер")
async def weather_right(message: Message, state: FSMContext):
    right_now = await state.get_data()
    await message.answer(
        text=f"{right_now['wind2']}")


@router.message(Weatherstates.weather_characteristic, F.text == "Давление")
async def weather_right(message: Message, state: FSMContext):
    right_now = await state.get_data()
    await message.answer(
        text=f"{right_now['pressure2']}")


@router.message(Weatherstates.weather_characteristic, F.text == "Влажность")
async def weather_right(message: Message, state: FSMContext):
    right_now = await state.get_data()
    await message.answer(
        text=f"{right_now['humididty2']}")


# this function geocode name location and after get html page and parsing this page.After this steps i get dict with keys(numbers) and values(characteristicks)
async def testforme1(x):
    stroka2 = ""
    async with Nominatim(
            user_agent="Google Maps",
            adapter_factory=AioHTTPAdapter,
            timeout=10) as geolocator:
        replicat = "".join(i if i.isalpha() else " " for i in x.lower())
        location = await geolocator.geocode(f"{x}")
        if location == None:
            return None
        locationrevers = await geolocator.reverse(f"{location.latitude}, {location.longitude}", language='en')
        if "town" in locationrevers.raw["address"]:
            gorod_for_url = locationrevers.raw["address"]["town"]
        elif "city" in locationrevers.raw["address"]:
            gorod_for_url = locationrevers.raw["address"]["city"]
        elif 'state' in locationrevers.raw["address"]:
            gorod_for_url = locationrevers.raw["address"]["state"]
    if " " in gorod_for_url:
        x = f"https://yandex.ru/pogoda/ru/{"".join(gorod_for_url.lower().split(" "))}?lat=" + str(
            locationrevers.latitude) + "&lon=" + str(locationrevers.longitude)
    else:
        x = f"https://yandex.ru/pogoda/ru/{"".join(gorod_for_url.lower())}?lat=" + str(
            locationrevers.latitude) + "&lon=" + str(locationrevers.longitude)
    async with aiohttp.ClientSession() as session:
        async with session.get(x) as resp:
            soup = BeautifulSoup(await resp.text(), "lxml")
            title = soup.title
            s = soup.find("article")
            x = s.find("p", class_="A11Y_visuallyHidden__y0sw0 visuallyHidden")
            for i in x:
                stroka2 += i
            stroka = stroka2.split(".")
            if "Температура" in stroka[1]:
                slovar_for_characterisitcks = {}
                slovar_for_characterisitcks[0] = stroka[0]
                slovar_for_characterisitcks[1] = stroka[0]
                for i in range(6):
                    if i == 0 or i == 1:
                        slovar_for_characterisitcks[i] = stroka[0]
                    else:
                        slovar_for_characterisitcks[i] = stroka[i - 1]
            else:
                slovar_for_characterisitcks = {}
                for i in range(6):
                    slovar_for_characterisitcks[i] = stroka[i]
            return slovar_for_characterisitcks


# this function for geocoding coordinates
async def for_coordinates(x):
    stroka2 = ""
    async with Nominatim(
            user_agent="Google Maps",
            adapter_factory=AioHTTPAdapter,
            timeout=10) as geolocator:
        location1 = x.split(", ")
        locationrevers = await geolocator.reverse(f"{location1[0]}, {location1[1]}", language='ru')
        if "town" in locationrevers.raw["address"]:
            gorod_for_url = locationrevers.raw["address"]["town"]
        elif "city" in locationrevers.raw["address"]:
            gorod_for_url = locationrevers.raw["address"]["city"]
        elif 'state' in locationrevers.raw["address"]:
            gorod_for_url = locationrevers.raw["address"]["state"]
        location_for_user = []
        location_for_iteration = str(locationrevers).split(", ")
        for j in location_for_iteration:
            if "округ" in j:
                return ", ".join(location_for_user[::-1])
            else:
                location_for_user.append(j)
