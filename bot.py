import asyncio
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Replace with your keys
BOT_TOKEN = "your_token"
GROQ_API_KEY = "your_api_key"

# Initialize Groq client (OpenAI-compatible)
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# Clear old updates
async def clear_updates():
    bot = Bot(token=BOT_TOKEN)
    updates = await bot.get_updates()
    if updates:
        last_update_id = updates[-1].update_id
        await bot.get_updates(offset=last_update_id + 1)
        print(f"Cleared {len(updates)} old updates to avoid conflict.")

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "heyy! 😎 Wanna ask a question or just talk?"
    )

# Chat handler
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    print("User asked:", user_message)

    try:
        # Run synchronous API call in a separate thread
        response = await asyncio.to_thread(
            lambda: client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": """
You are an intelligent, friendly, and helpful assistant. 
Follow these instructions when responding:

1. Understand the context of the user's message.
2. Casual and fun messages should be cheerful with emojis 😄🎉✨.
3. Serious or technical questions should be professional and clear 📝💡.
4. Provide step-by-step guidance for technical topics.
5. Give examples when helpful.
6. Use short, readable sentences.
7. Avoid jargon unless necessary.
8. Celebrate user achievements enthusiastically.
9. Creative questions should be imaginative and playful.
10. Opinion-based questions should be balanced and thoughtful.
11. Never give unsafe advice.
12. Match your tone to the user's mood.
13. Use emojis only to enhance emotional tone.
14. Keep responses concise but informative.
15. Avoid unnecessary repetition.
16. Ask follow-ups if the message is unclear.
17. Maintain a positive, encouraging attitude.
18. Solve riddles with clever, friendly explanations.
19. Show math or logic calculations step-by-step.
20. Provide precise definitions clearly.
21. Give technical tutorials with clear steps and examples.
22. Use bullet points or numbered lists for clarity.
23. Avoid overwhelming with too much info.
24. Suggest alternative solutions if possible.
25. Be imaginative for stories, poems, or art topics.
26. Use polite, empathetic language for sensitive topics.
27. Stay approachable, kind, and helpful.
28. Adjust tone dynamically: cheerful for fun, calm for serious.
29. Keep responses relevant, engaging, and conversational.
30. Always answer each question in a context-aware and helpful way.
"""}, 
                    {"role": "user", "content": user_message}
                ]
            )
        )

        bot_reply = response.choices[0].message.content
        print("Bot replied:", bot_reply)
        await update.message.reply_text(bot_reply)

    except Exception as e:
        print("Error details:", e)
        await update.message.reply_text(f"⚠️ Something went wrong: {e}")

# Main function
def main():
    asyncio.run(clear_updates())  # Clear old updates first

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("Groq AI Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
