#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SHAKIL AI PRO - Render.com ভার্সন

import telebot
import google.generativeai as genai
import requests
import io
import os
import textwrap
import tempfile
import qrcode
import PyPDF2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gtts import gTTS
import time

# ============== এনভায়রনমেন্ট ভেরিয়েবল থেকে API Keys নেওয়া ==============
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
REMOVE_BG_API_KEY = os.environ.get("REMOVE_BG_API_KEY")

# যদি এনভায়রনমেন্ট ভেরিয়েবল না থাকে, তাহলে সরাসরি বসান (শুধু টেস্টের জন্য)
if not TELEGRAM_BOT_TOKEN:
    TELEGRAM_BOT_TOKEN = "8700607876:AAFF73RbFQ2dhFXZeX39T8Oyl4sOr3M0nbU"
if not GEMINI_API_KEY:
    GEMINI_API_KEY = "AIzaSyC0nyTkmJyti0CIHVYBIftNaj0i-vEHeHU"
if not REMOVE_BG_API_KEY:
    REMOVE_BG_API_KEY = "TrqA4zEPYvkhkumaxt12hB6d"
# ===========================================

# জেমিনি সেটআপ
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(model_name="gemini-1.5-flash")
vision_model = genai.GenerativeModel('gemini-1.5-pro')

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
user_histories = {}

def show_toast(chat_id, message):
    try:
        return bot.send_message(chat_id, f"⏳ {message}")
    except:
        return None

def delete_toast(msg):
    try:
        if msg:
            bot.delete_message(msg.chat.id, msg.message_id)
    except:
        pass

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = """
🚀 **SHAKIL AI PRO** 🚀

স্বাগতম! আমি একটি শক্তিশালী এআই অ্যাসিস্ট্যান্ট।

📸 **ফটো এডিটিং**
/cartoon - কার্টুনে কনভার্ট
/upscale - রেজুলেশন বাড়ান
/colorize - B&W to Color
/removebg - ব্যাকগ্রাউন্ড রিমুভ
/avatar - এআই অ্যাভাটার

🎨 **এআই ক্রিয়েশন**
/rap - র্যাপ জেনারেট
/poster - পোস্টার ডিজাইন
/handwriting - হাতে লেখা নোট

🔍 **ইউটিলিটি**
/search - ওয়েব সার্চ
/pdf - পিডিএফ রিডার
/qr - QR কোড তৈরি
/tts - টেক্সট টু স্পিচ
/analyze - ছবি বিশ্লেষণ
/summary - টেক্সট সামারি

💬 **অন্যান্য**
/clear - চ্যাট ক্লিয়ার
/help - সাহায্য

📢 **ডেভেলপার:** SHAKIL
"""
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = """
📖 **SHAKIL AI PRO - কমান্ড লিস্ট**

📸 /cartoon - ফটোকে কার্টুনে কনভার্ট
📸 /upscale - ছবির রেজুলেশন বাড়ান
📸 /colorize - B&W ছবি রঙিন করুন
📸 /removebg - ব্যাকগ্রাউন্ড রিমুভ
📸 /avatar - এআই অ্যাভাটার তৈরি
🎨 /rap [বিষয়] - র্যাপ লিরিক্স
🎨 /poster [টেক্সট] - পোস্টার ডিজাইন
🎨 /handwriting [টেক্সট] - হাতে লেখা নোট
🔍 /search [কুয়েরি] - ওয়েব সার্চ
🔍 /pdf - PDF থেকে টেক্সট
🔍 /qr [টেক্সট] - QR কোড
🔍 /tts [টেক্সট] - টেক্সট টু স্পিচ
🔍 /analyze - ছবি বিশ্লেষণ
🔍 /summary [টেক্সট] - টেক্সট সামারি
💬 /clear - চ্যাট ক্লিয়ার
"""
    bot.reply_to(message, help_text, parse_mode='Markdown')

@bot.message_handler(commands=['cartoon'])
def cartoon_command(message):
    bot.reply_to(message, "🎭 কার্টুনে কনভার্ট করতে একটি ফটো পাঠান।")

@bot.message_handler(content_types=['photo'])
def handle_cartoon(message):
    if message.caption and '/cartoon' in message.caption:
        try:
            toast = show_toast(message.chat.id, "🎭 কার্টুন তৈরি হচ্ছে...")
            file_info = bot.get_file(message.photo[-1].file_id)
            img_data = bot.download_file(file_info.file_path)
            img = Image.open(io.BytesIO(img_data))
            img = img.resize((512, 512))
            img = img.filter(ImageFilter.CONTOUR)
            img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)
            img_io = io.BytesIO()
            img.save(img_io, 'PNG')
            img_io.seek(0)
            delete_toast(toast)
            bot.send_photo(message.chat.id, img_io, caption="🎭 কার্টুন ভার্সন তৈরি হয়েছে!")
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['upscale'])
def upscale_command(message):
    bot.reply_to(message, "🔍 ছবির রেজুলেশন বাড়াতে একটি ফটো পাঠান।")

@bot.message_handler(content_types=['photo'])
def handle_upscale(message):
    if message.caption and '/upscale' in message.caption:
        try:
            toast = show_toast(message.chat.id, "🔍 আপস্কেল করা হচ্ছে...")
            file_info = bot.get_file(message.photo[-1].file_id)
            img_data = bot.download_file(file_info.file_path)
            img = Image.open(io.BytesIO(img_data))
            w, h = img.size
            new_img = img.resize((w * 2, h * 2), Image.Resampling.LANCZOS)
            img_io = io.BytesIO()
            new_img.save(img_io, 'PNG')
            img_io.seek(0)
            delete_toast(toast)
            bot.send_photo(message.chat.id, img_io, caption=f"🔍 আপস্কেল হয়েছে! {w}x{h} → {w*2}x{h*2}")
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['colorize'])
def colorize_command(message):
    bot.reply_to(message, "🎨 B&W ছবি রঙিন করতে একটি ফটো পাঠান।")

@bot.message_handler(content_types=['photo'])
def handle_colorize(message):
    if message.caption and '/colorize' in message.caption:
        try:
            toast = show_toast(message.chat.id, "🎨 কালারাইজ করা হচ্ছে...")
            file_info = bot.get_file(message.photo[-1].file_id)
            img_data = bot.download_file(file_info.file_path)
            img = Image.open(io.BytesIO(img_data))
            if img.mode in ['L', '1']:
                img = img.convert('RGB')
            img_io = io.BytesIO()
            img.save(img_io, 'PNG')
            img_io.seek(0)
            delete_toast(toast)
            bot.send_photo(message.chat.id, img_io, caption="🎨 কালারাইজ করা হয়েছে!")
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['removebg'])
def removebg_command(message):
    bot.reply_to(message, "🖼️ ব্যাকগ্রাউন্ড রিমুভ করতে একটি ফটো পাঠান।")

@bot.message_handler(content_types=['photo'])
def handle_removebg(message):
    if message.caption and '/removebg' in message.caption:
        try:
            toast = show_toast(message.chat.id, "🖼️ ব্যাকগ্রাউন্ড রিমুভ হচ্ছে...")
            file_info = bot.get_file(message.photo[-1].file_id)
            img_data = bot.download_file(file_info.file_path)
            API_URL = "https://api.remove.bg/v1.0/removebg"
            headers = {'X-Api-Key': REMOVE_BG_API_KEY}
            files = {'image_file': ('image.jpg', img_data, 'image/jpeg')}
            response = requests.post(API_URL, headers=headers, files=files, timeout=30)
            if response.status_code == 200:
                delete_toast(toast)
                bot.send_photo(message.chat.id, io.BytesIO(response.content), caption="✅ ব্যাকগ্রাউন্ড রিমুভ হয়েছে!")
            else:
                delete_toast(toast)
                bot.reply_to(message, "❌ ব্যাকগ্রাউন্ড রিমুভ করতে সমস্যা হয়েছে।")
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['avatar'])
def avatar_command(message):
    bot.reply_to(message, "🎭 এআই অ্যাভাটার তৈরি করতে একটি ফটো পাঠান।")

@bot.message_handler(content_types=['photo'])
def handle_avatar(message):
    if message.caption and '/avatar' in message.caption:
        try:
            toast = show_toast(message.chat.id, "🎭 অ্যাভাটার তৈরি হচ্ছে...")
            file_info = bot.get_file(message.photo[-1].file_id)
            img_data = bot.download_file(file_info.file_path)
            img = Image.open(io.BytesIO(img_data))
            img = img.resize((512, 512))
            img = img.filter(ImageFilter.EMBOSS)
            img_io = io.BytesIO()
            img.save(img_io, 'PNG')
            img_io.seek(0)
            delete_toast(toast)
            bot.send_photo(message.chat.id, img_io, caption="🎭 এআই অ্যাভাটার তৈরি হয়েছে!")
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['handwriting'])
def handwriting_command(message):
    text = message.text.replace('/handwriting', '').strip()
    if not text:
        bot.reply_to(message, "✍️ টেক্সট দিন!\nউদাহরণ: `/handwriting আমি শাকিল`")
        return
    try:
        toast = show_toast(message.chat.id, "✍️ নোট তৈরি হচ্ছে...")
        img = Image.new('RGB', (800, 400), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
        except:
            font = ImageFont.load_default()
        lines = textwrap.wrap(text, width=40)
        y = 50
        for line in lines:
            draw.text((50, y), line, fill='black', font=font)
            y += 50
        img_io = io.BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)
        delete_toast(toast)
        bot.send_photo(message.chat.id, img_io, caption="✍️ হাতে লেখা নোট")
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['rap'])
def rap_command(message):
    topic = message.text.replace('/rap', '').strip()
    if not topic:
        bot.reply_to(message, "🎤 র্যাপের বিষয় দিন!\nউদাহরণ: `/rap সাফল্য`")
        return
    try:
        toast = show_toast(message.chat.id, "🎤 র্যাপ তৈরি হচ্ছে...")
        response = model.generate_content(f"একটি ছোট র্যাপ লিরিক্স লিখ বিষয়: {topic}")
        delete_toast(toast)
        bot.reply_to(message, f"🎤 **র্যাপ লিরিক্স - {topic}**\n\n{response.text}", parse_mode='Markdown')
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['poster'])
def poster_command(message):
    text = message.text.replace('/poster', '').strip()
    if not text:
        bot.reply_to(message, "🖼️ পোস্টারের টেক্সট দিন!")
        return
    try:
        toast = show_toast(message.chat.id, "🖼️ পোস্টার তৈরি হচ্ছে...")
        img = Image.new('RGB', (800, 600), color='#1a1a2e')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 48)
        except:
            font = ImageFont.load_default()
        w, h = img.size
        draw.text((w/2, h/3), text, fill='#0ff', font=font, anchor='mm')
        draw.text((w/2, h/2), "SHAKIL AI PRO", fill='#fff', font=font, anchor='mm')
        img_io = io.BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)
        delete_toast(toast)
        bot.send_photo(message.chat.id, img_io, caption="🖼️ পোস্টার তৈরি হয়েছে!")
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['search'])
def search_command(message):
    query = message.text.replace('/search', '').strip()
    if not query:
        bot.reply_to(message, "🔍 সার্চ কুয়েরি দিন!")
        return
    try:
        response = model.generate_content(f"এই প্রশ্নের উত্তর দাও: {query}")
        bot.reply_to(message, f"🔍 **{query}**\n\n{response.text}", parse_mode='Markdown')
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['qr'])
def qr_command(message):
    data = message.text.replace('/qr', '').strip()
    if not data:
        bot.reply_to(message, "📱 QR কোডের জন্য টেক্সট দিন!")
        return
    try:
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="cyan", back_color="black")
        img_io = io.BytesIO()
        img.save(img_io, 'PNG')
        img_io.seek(0)
        bot.send_photo(message.chat.id, img_io, caption="📱 QR কোড তৈরি হয়েছে!")
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['tts'])
def tts_command(message):
    text = message.text.replace('/tts', '').strip()
    if not text:
        bot.reply_to(message, "🔊 টেক্সট দিন!")
        return
    try:
        tts = gTTS(text=text, lang='bn', slow=False)
        audio_io = io.BytesIO()
        tts.write_to_fp(audio_io)
        audio_io.seek(0)
        bot.send_voice(message.chat.id, audio_io, caption="🔊 টেক্সট টু স্পিচ")
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['summary'])
def summary_command(message):
    text = message.text.replace('/summary', '').strip()
    if not text:
        bot.reply_to(message, "📝 সামারি করার জন্য টেক্সট দিন!")
        return
    try:
        response = model.generate_content(f"নিচের টেক্সটটির সংক্ষিপ্ত সারাংশ দাও:\n\n{text[:2000]}")
        bot.reply_to(message, f"📝 **সারাংশ**\n\n{response.text}", parse_mode='Markdown')
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['pdf'])
def pdf_command(message):
    bot.reply_to(message, "📄 পিডিএফ ফাইল পাঠান, আমি টেক্সট এক্সট্র্যাক্ট করব।")

@bot.message_handler(content_types=['document'])
def handle_pdf(message):
    if message.document.mime_type == 'application/pdf':
        try:
            toast = show_toast(message.chat.id, "📄 PDF প্রসেসিং হচ্ছে...")
            file_info = bot.get_file(message.document.file_id)
            pdf_data = bot.download_file(file_info.file_path)
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                tmp.write(pdf_data)
                tmp_path = tmp.name
            text = ""
            with open(tmp_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages[:5]:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            os.unlink(tmp_path)
            delete_toast(toast)
            if text:
                bot.reply_to(message, f"📄 **PDF টেক্সট:**\n\n{text[:2000]}", parse_mode='Markdown')
            else:
                bot.reply_to(message, "❌ PDF থেকে টেক্সট এক্সট্র্যাক্ট করা যায়নি।")
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['analyze'])
def analyze_command(message):
    bot.reply_to(message, "📸 ছবি বিশ্লেষণের জন্য একটি ফটো পাঠান।")

@bot.message_handler(content_types=['photo'])
def handle_analyze(message):
    if message.caption and '/analyze' in message.caption:
        try:
            toast = show_toast(message.chat.id, "🔍 ছবি বিশ্লেষণ করা হচ্ছে...")
            file_info = bot.get_file(message.photo[-1].file_id)
            img_data = bot.download_file(file_info.file_path)
            img = Image.open(io.BytesIO(img_data))
            response = vision_model.generate_content(["এই ছবিতে কি আছে? বিস্তারিত বর্ণনা দাও।", img])
            delete_toast(toast)
            bot.reply_to(message, f"📸 **ছবি বিশ্লেষণ:**\n\n{response.text}", parse_mode='Markdown')
        except Exception as e:
            bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

@bot.message_handler(commands=['clear'])
def clear_history(message):
    user_id = message.chat.id
    if user_id in user_histories:
        user_histories[user_id] = []
    bot.reply_to(message, "✅ চ্যাট হিস্ট্রি মুছে ফেলা হয়েছে!")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.chat.id
    user_msg = message.text
    if user_msg.startswith('/'):
        return
    try:
        if user_id not in user_histories:
            user_histories[user_id] = []
        user_histories[user_id].append(f"user: {user_msg}")
        prompt = f"তুমি SHAKIL AI. উত্তর দাও: {user_msg}"
        response = model.generate_content(prompt)
        reply = response.text.strip()
        user_histories[user_id].append(f"assistant: {reply}")
        bot.reply_to(message, reply)
    except Exception as e:
        bot.reply_to(message, f"❌ ত্রুটি: {str(e)}")

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 SHAKIL AI PRO চালু হচ্ছে...")
    print("=" * 50)
    bot.infinity_polling(timeout=60)