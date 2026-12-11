import os
import discord
from discord.ext import commands
import mercadopago

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
MP_TOKEN = os.getenv("MP_TOKEN")

sdk = mercadopago.SDK(MP_TOKEN)
bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())

async def gerar_pix(interaction):
    payment_data = {
        "transaction_amount": 25.00,
        "description": "Nitro 1 Mes - SYSTEM STORE",
        "payment_method_id": "pix",
        "payer": {"email": "nescaudelas3860@gmail.com"}
    }
    payment = sdk.payment().create(payment_data)
    resp = payment.get("response", {})
    pix_data = resp.get("point_of_interaction", {}).get("transaction_data", {})
    pix = pix_data.get("qr_code", "")

    if payment.get("status") != 201:
        await interaction.followup.send(f"Erro MP: {resp.get('message')}", ephemeral=True)
        return

    embed = discord.Embed(
        title="PAGAMENTO - SYSTEM STORE",
        description=f"Nitro 1 Mes - R$ 25,00\n\n**Pix Copia e Cola:**\n```{pix}```\n\nPague e envie o comprovante aqui!",
        color=0x0099FF
    )
    await interaction.followup.send(embed=embed, ephemeral=True)

class ComprarView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🛒 COMPRAR - R$ 25,00", style=discord.ButtonStyle.green, custom_id="comprar_nitro")
    async def comprar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        await gerar_pix(interaction)

@bot.event
