import os
import discord
from discord.ext import commands
import mercadopago

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
MP_TOKEN = os.getenv("MP_TOKEN")

sdk = mercadopago.SDK(MP_TOKEN)
bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot online: {bot.user}")

@bot.tree.command(name="comprar", description="Comprar Nitro 1 Mes")
async def comprar(interaction: discord.Interaction):
    payment_data = {
        "transaction_amount": 25.00,
        "description": "Nitro 1 Mes - SYSTEM STORE",
        "payment_method_id": "pix",
        "payer": {"email": "nescaudelas386@gmail.com"},
    }
    payment = sdk.payment().create(payment_data)
    print("MP RESPONSE:", payment)
    resp = payment.get("response", {})
    pix_data = resp.get("point_of_interaction", {}).get("transaction_data", {})
    pix = pix_data.get("qr_code", "") 
    if payment.get("status") != 201:
            msg = f"Erro MP: {resp.get('message', resp)}"
            await interaction.response.send_message(msg, ephemeral=True)
            return
    embed = discord.Embed(
        title="PAGAMENTO - SYSTEM STORE",
        description=f"Nitro 1 Mes - R$ 25,00\n\nPix copia e cola:\n`{pix}`\n\nApos pagar, mande o comprovante!",
        color=0x0099FF
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)

bot.run(DISCORD_TOKEN)
