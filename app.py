import json
from pathlib import Path
import urllib.parse
import urllib.request
import streamlit as st
import cv2
import numpy as np

st.set_page_config(page_title="LIKE SHOP — г. Манас", page_icon="🌿", layout="wide")

DATA_FILE = Path("like_shop_history.json")

PRESET_BARCODES = [
    ("Nutella", "3017620422003"),
    ("Coca-Cola", "5449000000996"),
    ("Oreo", "7622210449283"),
    ("Milka", "7622210100917"),
]

TECH_STORES = [
    {"name": "Amazon", "url": "https://www.amazon.com", "search_url": "https://www.amazon.com/s?k={query}",
     "description": "Электроника и гаджеты."},
    {"name": "DNS Shop", "url": "https://www.dns-shop.ru", "search_url": "https://www.dns-shop.ru/search/?q={query}",
     "description": "Видеокарты, процессоры, ноутбуки."},
    {"name": "Ситилинк", "url": "https://www.citilink.ru", "search_url": "https://www.citilink.ru/search/?text={query}",
     "description": "Компьютерное железо и периферия."},
]

GROCERY_STORES = [
    {"name": "Globus", "url": "https://globus-online.kg", "search_url": "https://globus-online.kg/catalog/?q={query}",
     "description": "Свежие продукты, выпечка и товары для дома."},
    {"name": "Народный", "url": "https://narodnyi.kg", "search_url": "https://narodnyi.kg/search?q={query}",
     "description": "Продукты питания на каждый день."},
    {"name": "Фрунзе", "url": "https://frunze.kg", "search_url": "https://frunze.kg/search/?q={query}",
     "description": "Широкий ассортимент и своя кулинария."},
]

MANAS_PLACES = [
    {
        "id": "sanzhyra",
        "name": "Санжыра",
        "type": "Ресторан",
        "cuisine": "Кыргызская и восточная кухня",
        "rating": 4.9,
        "reviews": 181,
        "avg_check": "1500 сом",
        "address": "г. Манас, ул. Курортная, 23л",
        "badge": "🏆 ТОП-1 по рейтингу",
        "map_url": "https://2gis.kg/dzhalal-abad/search/Санжыра",
        "instagram": "https://instagram.com",
        "cover_image": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=600&q=80",
        "dishes": [
            {"name": "Бешбармак с кониной", "category": "Основное", "price": 550, "weight": "450 г", "kcal": "780 ккал",
             "prep_time": "25 мин", "ingredients": ["Конина", "Лапша", "Бульон сорпо"], "allergens": "Глютен, яйцо",
             "notes": "Подаётся с бульоном.",
             "image": "https://images.unsplash.com/photo-1545248467-3316279f7243?w=400&q=80"},
            {"name": "Шашлык из баранины", "category": "Основное", "price": 480, "weight": "250 г", "kcal": "620 ккал",
             "prep_time": "20 мин", "ingredients": ["Баранина", "Лук", "Соус"], "allergens": "Нет",
             "notes": "На углях.", "image": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=400&q=80"},
            {"name": "Манты с рубленым мясом", "category": "Основное", "price": 380, "weight": "300 г",
             "kcal": "590 ккал", "prep_time": "20 мин", "ingredients": ["Говядина", "Лук", "Тесто"],
             "allergens": "Глютен, яйцо", "notes": "Со сметаной.",
             "image": "https://images.unsplash.com/photo-1498654896293-37aacf113fd9?w=400&q=80"},
        ],
    },
    {
        "id": "aurum",
        "name": "Aurum",
        "type": "Ресторан",
        "cuisine": "Восточная и европейская кухня, стейки",
        "rating": 4.8,
        "reviews": 362,
        "avg_check": "700 сом",
        "address": "г. Манас, ул. Абдурахманова, 10",
        "badge": "🔥 Лидер по отзывам",
        "map_url": "https://2gis.kg/dzhalal-abad/search/Aurum",
        "instagram": "https://instagram.com",
        "cover_image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600&q=80",
        "dishes": [
            {"name": "Плов праздничный", "category": "Основное", "price": 390, "weight": "380 г", "kcal": "680 ккал",
             "prep_time": "15 мин", "ingredients": ["Рис", "Говядина", "Морковь", "Нут"], "allergens": "Нет",
             "notes": "С салатом ачичук.",
             "image": "https://images.unsplash.com/photo-1633964913295-ceb43826e7c9?w=400&q=80"},
            {"name": "Стейк Рибай", "category": "Основное", "price": 890, "weight": "320 г", "kcal": "710 ккал",
             "prep_time": "22 мин", "ingredients": ["Говядина", "Овощи гриль", "Соус"], "allergens": "Лактоза",
             "notes": "Прожарка на выбор.",
             "image": "https://images.unsplash.com/photo-1544025162-d76694265947?w=400&q=80"},
            {"name": "Пицца Пепперони", "category": "Основное", "price": 520, "weight": "500 г", "kcal": "1150 ккал",
             "prep_time": "18 мин", "ingredients": ["Тесто", "Моцарелла", "Пепперони"], "allergens": "Глютен, лактоза",
             "notes": "На тонком тесте.",
             "image": "https://images.unsplash.com/photo-1628840042765-356cda07504e?w=400&q=80"},
        ],
    },
    {
        "id": "fener",
        "name": "Фенер",
        "type": "Ресторан",
        "cuisine": "Турецкая кухня, кебабы",
        "rating": 4.8,
        "reviews": 355,
        "avg_check": "560 сом",
        "address": "г. Манас, ул. Абдраманова, 1/1",
        "badge": "🇹🇷 Турецкая кухня",
        "map_url": "https://2gis.kg/dzhalal-abad/search/Фенер",
        "instagram": "https://instagram.com",
        "cover_image": "https://images.unsplash.com/photo-1552566626-52f8b828add9?w=600&q=80",
        "dishes": [
            {"name": "Искендер Кебаб", "category": "Основное", "price": 470, "weight": "360 г", "kcal": "740 ккал",
             "prep_time": "18 мин", "ingredients": ["Донер мясо", "Пита", "Йогурт", "Масло"],
             "allergens": "Глютен, лактоза", "notes": "С маслом.",
             "image": "https://images.unsplash.com/photo-1529692236671-f1f6cf9683ba?w=400&q=80"},
            {"name": "Пиде с фаршем", "category": "Основное", "price": 420, "weight": "340 г", "kcal": "790 ккал",
             "prep_time": "15 мин", "ingredients": ["Тесто", "Фарш говяжий", "Сыр"], "allergens": "Глютен, лактоза",
             "notes": "Турецкая пицца.",
             "image": "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400&q=80"},
        ],
    },
    {
        "id": "vyjimka",
        "name": "Выжимка",
        "type": "Кофейня",
        "cuisine": "Авторский кофе, завтраки, сэндвичи",
        "rating": 4.9,
        "reviews": 275,
        "avg_check": "400 сом",
        "address": "г. Манас, ул. Токтогула, 51",
        "badge": "☕ Лучшая кофейня",
        "map_url": "https://2gis.kg/dzhalal-abad/search/Выжимка",
        "instagram": "https://instagram.com",
        "cover_image": "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=600&q=80",
        "dishes": [
            {"name": "Фирменный Раф", "category": "Напитки", "price": 220, "weight": "350 мл", "kcal": "290 ккал",
             "prep_time": "5 мин", "ingredients": ["Эспрессо", "Сливки 10%", "Сироп"], "allergens": "Лактоза",
             "notes": "Нежная пенка.",
             "image": "https://images.unsplash.com/photo-1541167760496-1628856ab772?w=400&q=80"},
            {"name": "Сэндвич с курицей и песто", "category": "Завтраки", "price": 260, "weight": "220 г",
             "kcal": "430 ккал", "prep_time": "8 мин", "ingredients": ["Чиабатта", "Курица", "Моцарелла", "Песто"],
             "allergens": "Глютен, лактоза, орехи", "notes": "Сытный завтрак.",
             "image": "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=400&q=80"},
            {"name": "Авокадо-тост с яйцом пашот", "category": "Завтраки", "price": 310, "weight": "190 г",
             "kcal": "360 ккал", "prep_time": "7 мин", "ingredients": ["Хлеб", "Авокадо", "Яйцо пашот"],
             "allergens": "Глютен, яйцо", "notes": "Лёгкий завтрак.",
             "image": "https://images.unsplash.com/photo-1525351484163-7529414344d8?w=400&q=80"},
        ],
    },
    {
        "id": "mokko",
        "name": "Mokko",
        "type": "Кофейня",
        "cuisine": "Кофе, десерты, завтраки",
        "rating": 4.8,
        "reviews": 309,
        "avg_check": "750 сом",
        "address": "г. Манас, пр. Байзакова, 17",
        "badge": "🥐 Популярная кофейня",
        "map_url": "https://2gis.kg/dzhalal-abad/search/Mokko",
        "instagram": "https://instagram.com",
        "cover_image": "https://images.unsplash.com/photo-1442512595331-e89e73853f31?w=600&q=80",
        "dishes": [
            {"name": "Капучино классический", "category": "Напитки", "price": 190, "weight": "300 мл",
             "kcal": "145 ккал", "prep_time": "4 мин", "ingredients": ["Эспрессо", "Молоко 3.2%"],
             "allergens": "Лактоза", "notes": "Классика.",
             "image": "https://images.unsplash.com/photo-1572442388796-11668a67e53d?w=400&q=80"},
            {"name": "Миндальный круассан", "category": "Десерты", "price": 240, "weight": "140 г", "kcal": "460 ккал",
             "prep_time": "3 мин", "ingredients": ["Тесто слоёное", "Крем франжипан", "Миндаль"],
             "allergens": "Глютен, орехи, яйца, лактоза", "notes": "Свежая выпечка.",
             "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=400&q=80"},
            {"name": "Чизкейк Нью-Йорк", "category": "Десерты", "price": 280, "weight": "150 г", "kcal": "510 ккал",
             "prep_time": "2 мин", "ingredients": ["Крем-чиз", "Песочная основа", "Сливки"],
             "allergens": "Глютен, лактоза, яйцо", "notes": "Десерт.",
             "image": "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?w=400&q=80"},
        ],
    },
    {
        "id": "kumcoffee",
        "name": "Kum Coffee",
        "type": "Кофейня",
        "cuisine": "Кофе на песке, десерты",
        "rating": 4.8,
        "reviews": 55,
        "avg_check": "500 сом",
        "address": "г. Манас, ул. Курманбек, 7к",
        "badge": "🏜 Кофе на песке",
        "map_url": "https://2gis.kg/dzhalal-abad/search/Kum%20Coffee",
        "instagram": "https://instagram.com",
        "cover_image": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=600&q=80",
        "dishes": [
            {"name": "Кофе по-турецки на песке", "category": "Напитки", "price": 210, "weight": "120 мл",
             "kcal": "15 ккал", "prep_time": "7 мин", "ingredients": ["Арабика", "Вода"], "allergens": "Нет",
             "notes": "С водой и лукумом.",
             "image": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400&q=80"},
            {"name": "Горячий шоколад с маршмеллоу", "category": "Напитки", "price": 250, "weight": "250 мл",
             "kcal": "380 ккал", "prep_time": "6 мин", "ingredients": ["Шоколад", "Молоко", "Маршмеллоу"],
             "allergens": "Лактоза", "notes": "Согревающий напиток.",
             "image": "https://images.unsplash.com/photo-1542990253-0d0f5be5f0ed?w=400&q=80"},
        ],
    },
]

API_URL = "https://world.openfoodfacts.org/api/v0/product/{code}.json"


def fmt_num(value, unit: str) -> str:
    if value is None:
        return "—"
    try:
        return f"{float(value):.1f} {unit}"
    except (TypeError, ValueError):
        return "—"


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_product(code: str) -> dict:
    clean_code = "".join(ch for ch in code.strip() if ch.isdigit())
    if not clean_code:
        return {"error": "Введите штрихкод."}
    url = API_URL.format(code=urllib.parse.quote(clean_code))
    req = urllib.request.Request(url, headers={"User-Agent": "LikeShop/4.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception:
        return {"error": "Нет соединения с базой продуктов."}

    if payload.get("status") != 1:
        return {"found": False, "code": clean_code}

    p = payload.get("product", {})
    n = p.get("nutriments", {})
    return {
        "found": True,
        "code": clean_code,
        "name": (p.get("product_name_ru") or p.get("product_name") or "Товар").strip(),
        "brands": (p.get("brands") or "Бренд не указан").strip(),
        "ingredients": (p.get("ingredients_text_ru") or p.get("ingredients_text") or "Состав не указан.").strip(),
        "kcal": fmt_num(n.get("energy-kcal_100g"), "ккал"),
        "proteins": fmt_num(n.get("proteins_100g"), "г"),
        "fat": fmt_num(n.get("fat_100g"), "г"),
        "carbs": fmt_num(n.get("carbohydrates_100g"), "г"),
    }


def load_history() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


if "history" not in st.session_state:
    st.session_state.history = load_history()
if "selected_code" not in st.session_state:
    st.session_state.selected_code = ""
if "cart" not in st.session_state:
    st.session_state.cart = []
if "active_place_id" not in st.session_state:
    st.session_state.active_place_id = None

# --- ИНТЕРФЕЙС ---
st.title("♡ LIKE SHOP — г. Манас")
st.caption("Заказ блюд из ресторанов и кофеен, сканер продуктов и магазины")

cart_count = sum(item["qty"] for item in st.session_state.cart)
cart_tab_title = f"🛒 Корзина ({cart_count})" if cart_count > 0 else "🛒 Корзина"

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🍽 Рестораны и Меню",
    cart_tab_title,
    "🔍 Сканер продуктов",
    "🛒 Продукты",
    "💻 Техника",
    "🕘 Избранное",
])

with tab1:
    if st.session_state.active_place_id:
        current_place = next((p for p in MANAS_PLACES if p["id"] == st.session_state.active_place_id), None)
        if current_place:
            if st.button("⬅ Назад к списку всех заведений"):
                st.session_state.active_place_id = None
                st.rerun()

            st.markdown(f"## 🏛 {current_place['name']}")
            st.image(current_place["cover_image"], use_container_width=True)
            st.write(
                f"⭐ **{current_place['rating']}** ({current_place['reviews']} отзывов) • 📍 {current_place['address']} • Чек: {current_place['avg_check']}")
            st.caption(f"🍽 Кухня: {current_place['cuisine']} | ⚡ Доставка: ~30-45 мин")

            link_col1, link_col2 = st.columns(2)
            link_col1.link_button("📍 Открыть на карте 2GIS", current_place["map_url"], use_container_width=True)
            link_col2.link_button("📸 Страница в Instagram", current_place["instagram"], use_container_width=True)
            st.divider()

            categories = ["Все позиции"] + list(dict.fromkeys(d["category"] for d in current_place["dishes"]))
            selected_cat = st.radio("Категория меню:", categories, horizontal=True)

            st.subheader("📋 Меню заведения")
            for dish in current_place["dishes"]:
                if selected_cat != "Все позиции" and dish["category"] != selected_cat:
                    continue

                with st.container(border=True):
                    img_col, info_col, action_col = st.columns([1, 2, 1])
                    img_col.image(dish["image"], use_container_width=True)

                    info_col.markdown(f"### {dish['name']}")
                    info_col.write(
                        f"⚖️ Вес: **{dish['weight']}** | 🔥 Ккал: **{dish['kcal']}** | ⏱ Готовка: **{dish['prep_time']}**")
                    info_col.markdown(f"**Состав:** {', '.join(dish['ingredients'])}")
                    info_col.caption(f"⚠️ Аллергены: {dish['allergens']} | 💡 {dish['notes']}")

                    action_col.markdown(f"#### **{dish['price']} сом**")
                    if action_col.button("🛒 В корзину", key=f"in_{current_place['id']}_{dish['name']}",
                                         use_container_width=True):
                        found_item = next((item for item in st.session_state.cart if
                                           item["place"] == current_place["name"] and item["name"] == dish["name"]),
                                          None)
                        if found_item:
                            found_item["qty"] += 1
                        else:
                            st.session_state.cart.append({
                                "place": current_place["name"],
                                "name": dish["name"],
                                "price": dish["price"],
                                "weight": dish["weight"],
                                "qty": 1
                            })
                        st.toast(f"✅ Добавлено: {dish['name']}")
                        st.rerun()
        else:
            st.session_state.active_place_id = None
            st.rerun()
    else:
        st.subheader("🍽 Выберите ресторан или кофейню в г. Манас")
        c1, c2 = st.columns([2, 1])
        place_filter = c1.selectbox("Категория:", ["Все места", "Рестораны", "Кофейни"])
        search_query = c2.text_input("Поиск:", placeholder="Название заведения...")

        for place in MANAS_PLACES:
            if place_filter == "Рестораны" and place["type"] != "Ресторан":
                continue
            if place_filter == "Кофейни" and place["type"] != "Кофейня":
                continue
            if search_query.strip() and search_query.lower() not in place[
                "name"].lower() and search_query.lower() not in place["cuisine"].lower():
                continue

            with st.container(border=True):
                p_img, p_info, p_btn = st.columns([1, 2, 1])
                p_img.image(place["cover_image"], use_container_width=True)

                p_info.caption(place["badge"])
                p_info.markdown(f"### {place['name']} ({place['type']}) — ⭐ {place['rating']}")
                p_info.write(f"📍 {place['address']} • 💬 {place['reviews']} отзывов • Чек ~{place['avg_check']}")
                p_info.caption(f"🍴 {place['cuisine']}")

                if p_btn.button("👉 Войти в ресторан", key=f"enter_{place['id']}", type="primary",
                                use_container_width=True):
                    st.session_state.active_place_id = place["id"]
                    st.rerun()
                p_btn.link_button("📸 Instagram", place["instagram"], use_container_width=True)
                p_btn.link_button("🗺 2GIS", place["map_url"], use_container_width=True)

with tab2:
    st.subheader("🛒 Ваша корзина заказов")
    if not st.session_state.cart:
        st.info("Корзина пуста. Зайдите в любой ресторан на вкладке «🍽 Рестораны и Меню» и добавьте блюда.")
    else:
        total_sum = 0
        for idx, item in enumerate(st.session_state.cart):
            col_a, col_b, col_c, col_d = st.columns([2.5, 1, 1, 1])
            col_a.markdown(f"**{item['name']}**  \n*{item['place']}* ({item['weight']})")

            if col_b.button("➖", key=f"minus_{idx}"):
                if item["qty"] > 1:
                    item["qty"] -= 1
                else:
                    st.session_state.cart.pop(idx)
                st.rerun()
            col_b.write(f"**{item['qty']} шт.**")
            if col_b.button("➕", key=f"plus_{idx}"):
                item["qty"] += 1
                st.rerun()

            item_total = item['price'] * item['qty']
            col_c.markdown(f"**{item_total} сом**")
            if col_d.button("❌ Удалить", key=f"del_{idx}"):
                st.session_state.cart.pop(idx)
                st.rerun()
            total_sum += item_total

        st.divider()
        st.markdown(f"### Итого к оплате: **{total_sum} сом**")

        with st.form("order_form"):
            st.subheader("📦 Оформление доставки в г. Манас")
            name = st.text_input("Ваше имя:")
            phone = st.text_input("Номер телефона:")
            address = st.text_input("Адрес доставки:")
            payment_type = st.selectbox("Способ оплаты:", ["Наличными курьеру", "Перевод на карту (МБанк / О!Деньги)"])
            comment = st.text_area("Комментарий к заказу:")

            if st.form_submit_button("🚀 Подтвердить и отправить заказ", type="primary"):
                if not name or not phone or not address:
                    st.error("Пожалуйста, заполните имя, телефон и адрес доставки!")
                else:
                    st.success(
                        f"🎉 Спасибо, {name}! Заказ на сумму **{total_sum} сом** ({payment_type}) оформлен. Курьер свяжется по номеру {phone}.")
                    st.session_state.cart = []

with tab3:
    st.subheader("🔍 Сканер продуктов через камеру и поиск")

    camera_file = st.camera_input("Сделать фото товара / штрихкода")

    c_l, c_r = st.columns([1, 1.4])
    with c_l:
        code = st.text_input("Или введите штрихкод вручную:", value=st.session_state.selected_code)
        find = st.button("Найти", type="primary")
        for lbl, bc in PRESET_BARCODES:
            if st.button(lbl):
                st.session_state.selected_code = bc
                find = True
                code = bc
    with c_r:
        target_code = code.strip()
        if camera_file is not None:
            bytes_data = camera_file.getvalue()
            np_arr = np.frombuffer(bytes_data, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            detector = cv2.QRCodeDetector()
            qr_data, _, _ = detector.detectAndDecode(img)
            if qr_data:
                target_code = qr_data
                st.success(f"🎯 Распознан QR: {qr_data}")
            else:
                st.info("📷 Снимок получен. Если это штрихкод, введите его цифры слева.")

        if (find or target_code):
            res = fetch_product(target_code)
            if res.get("error"):
                st.error(res["error"])
            elif not res.get("found"):
                st.warning("Товар не найден.")
            else:
                st.subheader(res["name"])
                st.write(
                    f"Бренд: {res['brands']} | Калории: {res['kcal']} | Б: {res['proteins']} | Ж: {res['fat']} | У: {res['carbs']}")
                st.info(res["ingredients"])

with tab4:
    st.subheader("🛒 Продукты")
    q = st.text_input("Поиск продуктов:", "")
    for s in GROCERY_STORES:
        with st.container(border=True):
            st.markdown(f"#### {s['name']}")
            st.write(s["description"])
            link = s["search_url"].format(query=urllib.parse.quote_plus(q)) if q else s["url"]
            st.link_button("Открыть", link, use_container_width=True)

with tab5:
    st.subheader("💻 Техника")
    t_q = st.text_input("Поиск техники:", "")
    for s in TECH_STORES:
        with st.container(border=True):
            st.markdown(f"#### {s['name']}")
            st.write(s["description"])
            link = s["search_url"].format(query=urllib.parse.quote_plus(t_q)) if t_q else s["url"]
            st.link_button("Открыть", link, use_container_width=True)

with tab6:
    st.subheader("⭐ Избранное")
    favs = [x for x in st.session_state.history if x.get("favorite")]
    if not favs:
        st.info("Пусто.")
    else:
        for item in favs:
            st.markdown(f"- **{item['name']}**")