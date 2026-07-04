import json
import os
import asyncio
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


class AdminStates(StatesGroup):
    add_config = State()
    add_config_price = State()
    delete_config = State()
    add_admin = State()
    delete_admin = State()
    set_channel = State()
    set_support = State()


def load_data():
    if not os.path.exists(DATA_FILE):
        data = {
            "admins": [8819057191],
            "channel": "",
            "support": "",
            "configs": []
        }
        save_data(data)
        return data
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


data = load_data()


def is_admin(user_id):
    return user_id in data["admins"]


async def check_join(user_id):
    if not data["channel"]:
        return True
    try:
        member = await bot.get_chat_member(data["channel"], user_id)
        return member.status in ["member", "creator", "administrator", "restricted"]
    except:
        return True


@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    await msg.answer("👋 سلام")


@dp.message_handler(commands=["adsiagh"])
async def admin_panel(msg: types.Message):
    if not is_admin(msg.from_user.id):
        await msg.answer("❌ ادمین نیستی")
        return

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➕ افزودن کانفیگ", "❌ حذف کانفیگ")
    kb.add("👤 ادمین اضافه", "🚫 ادمین حذف")
    kb.add("📢 کانال تنظیم", "🧑‍💻 پشتیبانی تنظیم")
    kb.add("📊 کانفیگ‌ها")

    await msg.answer("⚙️ پنل ادمین", reply_markup=kb)


@dp.message_handler(lambda m: m.text == "➕ افزودن کانفیگ")
async def add_config_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    await AdminStates.add_config.set()
    await msg.answer("نام:")


@dp.message_handler(state=AdminStates.add_config)
async def add_config_name(msg: types.Message, state: FSMContext):
    await state.update_data(config_name=msg.text)
    await AdminStates.add_config_price.set()
    await msg.answer("قیمت:")


@dp.message_handler(state=AdminStates.add_config_price)
async def add_config_price(msg: types.Message, state: FSMContext):
    data_state = await state.get_data()
    config_name = data_state["config_name"]
    
    data["configs"].append({"name": config_name, "price": msg.text})
    save_data(data)
    
    await msg.answer(f"✅ اضافه شد")
    await state.finish()


@dp.message_handler(lambda m: m.text == "❌ حذف کانفیگ")
async def delete_config_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return

    if not data["configs"]:
        await msg.answer("کانفیگ نیست")
        return

    text = "انتخاب کنید:\n"
    for i, config in enumerate(data["configs"], 1):
        text += f"{i}. {config['name']}\n"

    await AdminStates.delete_config.set()
    await msg.answer(text)


@dp.message_handler(state=AdminStates.delete_config)
async def delete_config_confirm(msg: types.Message, state: FSMContext):
    try:
        idx = int(msg.text) - 1
        if 0 <= idx < len(data["configs"]):
            data["configs"].pop(idx)
            save_data(data)
            await msg.answer("❌ حذف شد")
        else:
            await msg.answer("❌ عدد غلط")
    except:
        await msg.answer("❌ عدد وارد کن")
    
    await state.finish()


@dp.message_handler(lambda m: m.text == "👤 ادمین اضافه")
async def add_admin_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.add_admin.set()
    await msg.answer("ID:")


@dp.message_handler(state=AdminStates.add_admin)
async def add_admin_confirm(msg: types.Message, state: FSMContext):
    try:
        user_id = int(msg.text)
        if user_id not in data["admins"]:
            data["admins"].append(user_id)
            save_data(data)
            await msg.answer(f"✅ اضافه شد")
        else:
            await msg.answer("⚠️ از قبل ادمین")
    except:
        await msg.answer("❌ ID معتبر نیست")
    
    await state.finish()


@dp.message_handler(lambda m: m.text == "🚫 ادمین حذف")
async def delete_admin_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return

    text = "لیست:\n"
    for i, admin_id in enumerate(data["admins"], 1):
        text += f"{i}. {admin_id}\n"

    await AdminStates.delete_admin.set()
    await msg.answer(text)


@dp.message_handler(state=AdminStates.delete_admin)
async def delete_admin_confirm(msg: types.Message, state: FSMContext):
    try:
        idx = int(msg.text) - 1
        if 0 <= idx < len(data["admins"]):
            data["admins"].pop(idx)
            save_data(data)
            await msg.answer("❌ حذف شد")
        else:
            await msg.answer("❌ عدد غلط")
    except:
        await msg.answer("❌ عدد وارد کن")
    
    await state.finish()


@dp.message_handler(lambda m: m.text == "📢 کانال تنظیم")
async def set_channel_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.set_channel.set()
    await msg.answer("کانال ID:")


@dp.message_handler(state=AdminStates.set_channel)
async def set_channel_confirm(msg: types.Message, state: FSMContext):
    data["channel"] = msg.text
    save_data(data)
    await msg.answer(f"✅ تنظیم شد")
    await state.finish()


@dp.message_handler(lambda m: m.text == "🧑‍💻 پشتیبانی تنظیم")
async def set_support_start(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    await AdminStates.set_support.set()
    await msg.answer("لینک:")


@dp.message_handler(state=AdminStates.set_support)
async def set_support_confirm(msg: types.Message, state: FSMContext):
    data["support"] = msg.text
    save_data(data)
    await msg.answer(f"✅ تنظیم شد")
    await state.finish()


@dp.message_handler(lambda m: m.text == "📊 کانفیگ‌ها")
async def view_configs(msg: types.Message):
    if not is_admin(msg.from_user.id):
        return
    
    if not data["configs"]:
        await msg.answer("ندارم")
        return
    
    text = "لیست:\n"
    for i, config in enumerate(data["configs"], 1):
        text += f"{i}. {config['name']} - {config['price']}\n"
    
    await msg.answer(text)


@dp.message_handler()
async def echo(msg: types.Message):
    await msg.answer("متوجه نشدم")


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
