from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)
from datetime import timedelta
from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.getenv("TOKEN")


async def pomodoro_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id

    jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    for job in jobs:
        job.schedule_removal()

    context.job_queue.run_once(
        work_finished,
        when=timedelta(minutes=1),
        chat_id=chat_id,
        name=str(chat_id)
    )
    await update.message.reply_text("pomodoro vaqti boshlandi")
    # 1. chat_id ni ol
    # 2. eski joblarni o‘chir
    # 3. 25 minutlik job yarat


async def work_finished(context: ContextTypes.DEFAULT_TYPE):

    chat_id = context.job.chat_id

    await context.bot.send_message(
        chat_id=chat_id,
        text="Tanafus vaqti \n5 minut dam oling!"
    )

    context.job_queue.run_once(
        break_finished,
        when=timedelta(minutes=1),
        chat_id=chat_id,
        name=str(chat_id)
    )
    # 1. "Tanaffus boshlandi" deb yoz
    # 2. 5 minutlik yangi job yarat

async def break_finished(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.chat_id

    await context.bot.send_message(
        chat_id=chat_id,
       text="Pomodoro tugadi")


    # "Pomodoro tugadi" deb yoz
    


async def pomodoro_stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_user.id
    

    jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    for job in jobs:
        job.schedule_removal()

    await update.message.reply_text("Pomodoro to'xtatildi!")

    if not jobs:
        await update.message.reply_text("sizda aktiv pomodoro yo'q")
    # barcha joblarni to‘xtat
    


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("pomodoro_start", pomodoro_start))
    app.add_handler(CommandHandler("pomodoro_stop", pomodoro_stop))

    
    print("Bot ishga tushdi ...")
    app.run_polling()

if __name__ == "__main__":
    main()