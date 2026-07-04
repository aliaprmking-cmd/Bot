import json
import os
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.utils import executor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "8819057191:AAFC6ZJRG9-zPXO_C-5wHHtUifbEVpsnTG8"

try:
    bot = Bot(token=TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(bot, storage=storage)
    logger.info("✅ Bot initialized successfully")
except Exception as e:
    logger.error(f"❌ Error initializing bot: {e}")
    exit(1)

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
    try:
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
    except Exception as e:
        logger.error(f"❌ Error loading data: {e}")
        return {
            "admins": [8819057191],
            "channel": "",
            "support": "",
            "configs": []
        }


def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logger.error(f"❌ Error saving data: {e}")


data = load_data()


# ============ HELPER FUNCTIONS ============
def is_admin(user_id):
    return user_id in data["admins"]


async def check_join(user_id):
    if not data["channel"]:
        return True
    try:
        member = await bot.get_chat_member(data["channel"], user_id)
        return member.status in ["member", "creator", "administrator", "restricted"]
    except Exception as e:
        logger.warning(f"⚠️ Error checking join: {e}")
        return True


# ============ START COMMAND ============
@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    try:
        user_id = msg.from_user.id
        
        if not await check_join(user_id):
            await msg.answer("❌ برای استفاده از ربات باید عضو کانال شوید.")
            return

        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.add("📦 خرید کانفیگ", "🧑‍💻 پشتیبانی")

        await msg.answer("👋 خوش آمدید به ربات فروش کانفیگ", reply_markup=kb)
    except Exception as e:
        logger.error(f"❌ Error in start: {e}")
        await msg.answer("❌ خطایی رخ داد")


# ============ BUY CONFIG ============
@dp.message_handler(lambda m: m.text == "📦 خرید کانفیگ")
async def buy_config(msg: types.Message):
    try:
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
    except Exception as e:
        logger.error(f"❌ Error in buy_config: {e}")


# ============ SUPPORT ============
@dp.message_handler(lambda m: m.text == "🧑‍💻 پشتیبانی")
async def support(msg: types.Message):
    try:
        if data["support"]:
            await msg.answer(f"🧑‍💻 پشتیبانی:\n{data['support']}")
        else:
            await msg.answer("⛔ اطلاعات پشتیبانی تنظیم نشده است")
    except Exception as e:
        logger.error(f"❌ Error in support: {e}")


# ============ ADMIN PANEL ============
@dp.message_handler(commands=["adsiagh"])
async def admin_panel(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            await msg.answer("❌ شما ادمین نیستید")
            return

        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.add("➕ افزودن کانفیگ", "❌ حذف کانفیگ")
        kb.add("👤 افزودن ادمین", "🚫 حذف ادمین")
        kb.add("📢 تنظیم کانال", "🧑‍💻 تنظیم پشتیبانی")
        kb.add("📊 مشاهده کانفیگ‌ها")

        await msg.answer("⚙️ پنل ادمین", reply_markup=kb)
    except Exception as e:
        logger.error(f"❌ Error in admin_panel: {e}")


# ============ ADD CONFIG ============
@dp.message_handler(lambda m: m.text == "➕ افزودن کانفیگ")
async def add_config_start(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            return
        
        await AdminStates.add_config.set()
        await msg.answer("✍️ نام کانفیگ را وارد کنید (مثال: 5 گیگ 1 ماهه)")
    except Exception as e:
        logger.error(f"❌ Error in add_config_start: {e}")


@dp.message_handler(state=AdminStates.add_config)
async def add_config_name(msg: types.Message, state: FSMContext):
    try:
        config_name = msg.text
        await state.update_data(config_name=config_name)
        await AdminStates.add_config_price.set()
        await msg.answer("💰 قیمت کانفیگ را وارد کنید (مثال: 50000 تومان)")
    except Exception as e:
        logger.error(f"❌ Error in add_config_name: {e}")


@dp.message_handler(state=AdminStates.add_config_price)
async def add_config_price(msg: types.Message, state: FSMContext):
    try:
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
    except Exception as e:
        logger.error(f"❌ Error in add_config_price: {e}")


# ============ DELETE CONFIG ============
@dp.message_handler(lambda m: m.text == "❌ حذف کانفیگ")
async def delete_config_start(msg: types.Message):
    try:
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
    except Exception as e:
        logger.error(f"❌ Error in delete_config_start: {e}")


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
    except ValueError:
        await msg.answer("❌ لطفاً یک عدد وارد کنید")
    except Exception as e:
        logger.error(f"❌ Error in delete_config_confirm: {e}")
    
    await state.finish()


# ============ ADD ADMIN ============
@dp.message_handler(lambda m: m.text == "👤 افزودن ادمین")
async def add_admin_start(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            return
        
        await AdminStates.add_admin.set()
        await msg.answer("👤 شناسه کاربر را وارد کنید")
    except Exception as e:
        logger.error(f"❌ Error in add_admin_start: {e}")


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
    except ValueError:
        await msg.answer("❌ لطفاً یک شناسه معتبر وارد کنید")
    except Exception as e:
        logger.error(f"❌ Error in add_admin_confirm: {e}")
    
    await state.finish()


# ============ DELETE ADMIN ============
@dp.message_handler(lambda m: m.text == "🚫 حذف ادمین")
async def delete_admin_start(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            return

        text = "لیست ادمین‌ها:\n\n"
        for i, admin_id in enumerate(data["admins"], 1):
            text += f"{i}. {admin_id}\n"
        text += "\n(شماره را برای حذف بفرستید)"

        await AdminStates.delete_admin.set()
        await msg.answer(text)
    except Exception as e:
        logger.error(f"❌ Error in delete_admin_start: {e}")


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
    except ValueError:
        await msg.answer("❌ لطفاً یک عدد وارد کنید")
    except Exception as e:
        logger.error(f"❌ Error in delete_admin_confirm: {e}")
    
    await state.finish()


# ============ SET CHANNEL ============
@dp.message_handler(lambda m: m.text == "📢 تنظیم کانال")
async def set_channel_start(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            return
        
        await AdminStates.set_channel.set()
        await msg.answer("📢 آیدی کانال را وارد کنید (مثال: @mychannel یا -1001234567890)")
    except Exception as e:
        logger.error(f"❌ Error in set_channel_start: {e}")


@dp.message_handler(state=AdminStates.set_channel)
async def set_channel_confirm(msg: types.Message, state: FSMContext):
    try:
        data["channel"] = msg.text
        save_data(data)
        await msg.answer(f"✅ کانال تنظیم شد: {msg.text}")
        await state.finish()
    except Exception as e:
        logger.error(f"❌ Error in set_channel_confirm: {e}")


# ============ SET SUPPORT ============
@dp.message_handler(lambda m: m.text == "🧑‍💻 تنظیم پشتیبانی")
async def set_support_start(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            return
        
        await AdminStates.set_support.set()
        await msg.answer("🧑‍💻 لینک یا شناسه پشتیبانی را وارد کنید (مثال: @support یا https://t.me/support)")
    except Exception as e:
        logger.error(f"❌ Error in set_support_start: {e}")


@dp.message_handler(state=AdminStates.set_support)
async def set_support_confirm(msg: types.Message, state: FSMContext):
    try:
        data["support"] = msg.text
        save_data(data)
        await msg.answer(f"✅ پشتیبانی تنظیم شد: {msg.text}")
        await state.finish()
    except Exception as e:
        logger.error(f"❌ Error in set_support_confirm: {e}")


# ============ VIEW CONFIGS ============
@dp.message_handler(lambda m: m.text == "📊 مشاهده کانفیگ‌ها")
async def view_configs(msg: types.Message):
    try:
        if not is_admin(msg.from_user.id):
            return
        
        if not data["configs"]:
            return await msg.answer("⛔ کانفیگی موجود نیست")
        
        text = "📊 لیست کانفیگ‌ها:\n\n"
        for i, config in enumerate(data["configs"], 1):
            text += f"{i}. {config['name']} - {config['price']}\n"
        
        await msg.answer(text)
    except Exception as e:
        logger.error(f"❌ Error in view_configs: {e}")


# ============ ERROR HANDLER ============
@dp.errors_handler(exception=Exception)
async def handle_error(update: types.Update, exception: Exception):
    logger.error(f"❌ Unhandled exception: {exception}")
    return True


# ============ RUN BOT ============
async def on_startup(dp):
    logger.info("🚀 Bot started")


async def on_shutdown(dp):
    logger.info("🛑 Bot stopped")


if __name__ == "__main__":
    try:
        executor.start_polling(dp, on_startup=on_startup, on_shutdown=on_shutdown, skip_updates=True)
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        exit(1)
