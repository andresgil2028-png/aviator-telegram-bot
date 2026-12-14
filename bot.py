import os
import re
from statistics import mean, median
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

WELCOME = (
    "✈️ Aviator Stats Bot\\n\\n"
    "Puedo resumir multiplicadores que tú me envíes, pero no predecir "
    "el próximo resultado ni generar señales ganadoras. Aviator es aleatorio.\\n\\n"
    "Envía varios resultados separados por espacios o comas, por ejemplo: "
    "1.20, 2.40, 1.05, 7.10"
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Comandos disponibles:\\n"
        "/start — iniciar\\n"
        "/help — ayuda\\n\\n"
        "Para estadísticas, envía multiplicadores (ej. 1.20x, 2.50x, 8.00x). "
        "No compartas contraseñas ni tokens de MelBet."
    )

async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    values = []
    for match in re.findall(r"(?<![\\w])([0-9]+(?:[.,][0-9]+)?)\\s*x?", text.lower()):
        try:
            number = float(match.replace(",", "."))
            if number >= 1.0 and number <= 100000:
                values.append(number)
        except ValueError:
            pass

    if len(values) < 3:
        await update.message.reply_text(
            "Envíame al menos 3 multiplicadores separados por espacios o comas. "
            "Ejemplo: 1.15x, 2.30x, 1.01x, 4.20x"
        )
        return

    low = sum(v < 2 for v in values)
    mid = sum(2 <= v < 10 for v in values)
    high = sum(v >= 10 for v in values)
    result = (
        f"📊 Resumen descriptivo de {len(values)} rondas\\n\\n"
        f"Promedio: {mean(values):.2f}x\\n"
        f"Mediana: {median(values):.2f}x\\n"
        f"Menores de 2x: {low} ({low/len(values)*100:.1f}%)\\n"
        f"De 2x a menos de 10x: {mid} ({mid/len(values)*100:.1f}%)\\n"
        f"10x o más: {high} ({high/len(values)*100:.1f}%)\\n\\n"
        "⚠️ Esto describe datos pasados. No indica ni predice el siguiente "
        "multiplicador; cada ronda puede ser independiente. Juega responsablemente."
    )
    await update.message.reply_text(result)

def main():
    if not TOKEN:
        raise RuntimeError("Falta la variable TELEGRAM_BOT_TOKEN")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, analyze))
    app.run_polling()

if __name__ == "__main__":
    main()
