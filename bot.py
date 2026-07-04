import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.utils import executor

TOKEN = "8819057191:AAFC6ZJRG9-zPXO_C-5wHHtUifbEVpsnTG8"

bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

DATA_FILE = "data.json"


# ============ STATES ============
class AdminStates(StatesGroup):
    add_config = State()
    add_config_price = State()
    delete_config = State()
    add_admin = State()
    delete_admin = State()
    set_channel = State()
    set_support = State()


# ============ DATA MANAGEMENT ============
def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "admins": [8819057191],
            "channel": "",
            "support": "",
            "configs": []
        }
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


data = load_data()


# ============ HELPER FUNCTIONS ============
def is_admin(user_id):
    return user_id in data["admins"]


async def check_join(user_id):
    if not data["channel"]:
        return True
    try:
        member = await bot.get_chat_member(data["channel"], user_id)
        return member.status in ["member", "creator", "administrator"]
    except:
        return False


# ============ START COMMAND ============
@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    user_id = msg.from_user.id
    
    if not await check_join(user_id):
        await msg.answer("❌ برای استفاده از ربات باید عضو کانال شوید.")
        return

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📦 خرید کانفیگ", "🧑‍💻 پشتیبانی")

    await msg.answer("👋 خوش آمدید به ربات فروش کانفیگ", reply_markup=kb)


# ============ BUY CONFIG ============
@dp.message_handler(lambda m: m.text == "📦 خرید کانفیگ")
async def buy_config(msg: types.Message):
    user_id = msg.from_user.id
    
    if not await check_join(user_id):
        return await msg.answer("❌ ابتدا باید عضو کانال شوید")

    if not data["configs"]:
        return await msg.answer("⛔ فعلاً کانفیگی موجود نیست")

    text = "📦 کانفیگ‌های موجود:\n\n"
    for i, config in enumerate(data["configs"], 1):
        text += f"{i}. {config['name']} - {config['price']}\n"
    text += "\n💳 برای خرید با پشتیبانی تماس بگیرید"

    await msg.answer(text)


# ============ SUPPORT ============
@dp.message_handler(lambda m: m.text == "🧑‍💻 پشتیبانی")
async def support(msg: types.Message):
    if data["support"]:
        await msg.answer(f"🧑‍💻 پشتیبانی:\n{data['support']}")
    else:
        await msg.answer("⛔ اطلاعات پشتیبانی تنظیم نشده است")


# ============ ADMIN PANEL ============
@dp.message_handler(commands=["adsiagh"])
async def admin_panel(msg: types.Message):
    if not is_admin(msg.from_user.id):
        await msg.answer("❌ شما ادمین نیستید")
        return

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➕ افزودن کانفیگ", "❌ حذف کانفیگ")
    kb.add("👤 افزودن ادمین", "🚫 حذف ادمین")
    kb.add("📢 تنظیم کانال", "🧑‍💻 تنظیم پشتیبانی")
    kb.add("📊 مشاهده کانفیگ‌ها")

    await msg.answer("⚙️ پنل ادمین", reply_markup=kb)


# ============ ADD CONFIG ============
@dp.message_handler(lambda m: m.text == "➕ افزودن کانفیگ")
async def add_config_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.add_config.set()
    await msg.answer("✍️ نام کانفیگ را وارد کنید (مثال: 5 گیگ 1 ماهه)")


@dp.message_handler(state=AdminStates.add_config)
async def add_config_name(msg: types.Message, state: FSMContext):
    config_name = msg.text
    await state.update_data(config_name=config_name)
    await AdminStates.add_config_price.set()
    await msg.answer("💰 قیمت کانفیگ را وارد کنید (مثال: 50000 تومان)")


@dp.message_handler(state=AdminStates.add_config_price)
async def add_config_price(msg: types.Message, state: FSMContext):
    price = msg.text
    data_state = await state.get_data()
    config_name = data_state["config_name"]
    
    data["configs"].append({
        "name": config_name,
        "price": price
    })
    save_data(data)
    
    await msg.answer(f"✅ کانفیگ اضافه شد:\n📦 {config_name}\n💰 {price}")
    await state.finish()


# ============ DELETE CONFIG ============
@dp.message_handler(lambda m: m.text == "❌ حذف کانفیگ")
async def delete_config_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return

    if not data["configs"]:
        return await msg.answer("⛔ کانفیگی برای حذف نیست")

    text = "انتخاب کانفیگ برای حذف:\n\n"
    for i, config in enumerate(data["configs"], 1):
        text += f"{i}. {config['name']} - {config['price']}\n"
    text += "\n(شماره را بفرستید)"

    await AdminStates.delete_config.set()
    await msg.answer(text)


@dp.message_handler(state=AdminStates.delete_config)
async def delete_config_confirm(msg: types.Message, state: FSMContext):
    try:
        idx = int(msg.text) - 1
        if 0 <= idx < len(data["configs"]):
            removed = data["configs"].pop(idx)
            save_data(data)
            await msg.answer(f"🗑 حذف شد: {removed['name']}")
        else:
            await msg.answer("❌ شماره نامعتبر است")
    except:
        await msg.answer("❌ لطفاً یک عدد وارد کنید")
    
    await state.finish()


# ============ ADD ADMIN ============
@dp.message_handler(lambda m: m.text == "👤 افزودن ادمین")
async def add_admin_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.add_admin.set()
    await msg.answer("👤 شناسه کاربر را وارد کنید")


@dp.message_handler(state=AdminStates.add_admin)
async def add_admin_confirm(msg: types.Message, state: FSMContext):
    try:
        user_id = int(msg.text)
        if user_id not in data["admins"]:
            data["admins"].append(user_id)
            save_data(data)
            await msg.answer(f"✅ کاربر {user_id} به عنوان ادمین اضافه شد")
        else:
            await msg.answer("⚠️ این کاربر قبلاً ادمین است")
    except:
        await msg.answer("❌ لطفاً یک شناسه معتبر وارد کنید")
    
    await state.finish()


# ============ DELETE ADMIN ============
@dp.message_handler(lambda m: m.text == "🚫 حذف ادمین")
async def delete_admin_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return

    text = "لیست ادمین‌ها:\n\n"
    for i, admin_id in enumerate(data["admins"], 1):
        text += f"{i}. {admin_id}\n"
    text += "\n(شماره را برای حذف بفرستید)"

    await AdminStates.delete_admin.set()
    await msg.answer(text)


@dp.message_handler(state=AdminStates.delete_admin)
async def delete_admin_confirm(msg: types.Message, state: FSMContext):
    try:
        idx = int(msg.text) - 1
        if 0 <= idx < len(data["admins"]):
            removed_admin = data["admins"].pop(idx)
            save_data(data)
            await msg.answer(f"🚫 ادمین حذف شد: {removed_admin}")
        else:
            await msg.answer("❌ شماره نامعتبر است")
    except:
        await msg.answer("❌ لطفاً یک عدد وارد کنید")
    
    await state.finish()


# ============ SET CHANNEL ============
@dp.message_handler(lambda m: m.text == "📢 تنظیم کانال")
async def set_channel_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.set_channel.set()
    await msg.answer("📢 آیدی کانال را وارد کنید (مثال: @mychannel یا -1001234567890)")


@dp.message_handler(state=AdminStates.set_channel)
async def set_channel_confirm(msg: types.Message, state: FSMContext):
    data["channel"] = msg.text
    save_data(data)
    await msg.answer(f"✅ کانال تنظیم شد: {msg.text}")
    await state.finish()


# ============ SET SUPPORT ============
@dp.message_handler(lambda m: m.text == "🧑‍💻 تنظیم پشتیبانی")
async def set_support_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.set_support.set()
    await msg.answer("🧑‍💻 لینک یا شناسه پشتیبانی را وارد کنید (مثال: @support یا https://t.me/support)")


@dp.message_handler(state=AdminStates.set_support)
async def set_support_confirm(msg: types.Message, state: FSMContext):
    data["support"] = msg.text
    save_data(data)
    await msg.answer(f"✅ پشتیبانی تنظیم شد: {msg.text}")
    await state.finish()


# ============ VIEW CONFIGS ============
@dp.message_handler(lambda m: m.text == "📊 مشاهده کانفیگ‌ها")
async def view_configs(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    if not data["configs"]:
        return await msg.answer("⛔ کانفیگی موجود نیست")
    
    text = "📊 لیست کانفیگ‌ها:\n\n"
    for i, config in enumerate(data["configs"], 1):
        text += f"{i}. {config['name']} - {config['price']}\n"
    
    await msg.answer(text)


# ============ RUN BOT ============
if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
