import os
import discord
import mercadopago
from discord.ext import commands

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
MP_TOKEN = os.getenv("MP_TOKEN")

sdk = mercadopago.SDK(MP_TOKEN)
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

async def gerar_pix(interaction):
    payment_data = {
        "transaction_amount": 25.00,
        "description": "Nitro 1 Mes - SYSTEM STORE",
        "payment_method_id": "pix",
        "payer": {"email": "nescaudelas38600@gmail.com"}
    }
    payment = sdk.payment().create(payment_data)
    print("MP DEBUG:", payment)
    resp = payment.get("response", {})
    pix_data = resp.get("point_of_interaction", {}).get("transaction_data", {})
    pix = pix_data.get("qr_code", "")
    if not pix:
        await interaction.followup.send(f"DEBUG MP status={payment.get('status')} resp={resp}", ephemeral=True)
        return
    if payment.get("status") != 201:
        await interaction.followup.send("Erro ao gerar PIX", ephemeral=True)
        return
    embed = discord.Embed(
        title="PAGAMENTO - SYSTEM STORE",
        description="Nitro 1 Mes - R$ 25,00",
        color=0x0099FF
    )
    embed.add_field(name="PIX", value=pix, inline=False)
    await interaction.followup.send(embed=embed, ephemeral=True)

class ComprarView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="COMPRAR - R$ 25,00",
        style=discord.ButtonStyle.green,
        custom_id="comprar_nitro"
    )
    async def comprar(self, interaction, button):
        await interaction.response.defer(ephemeral=True)
        await gerar_pix(interaction)

@bot.event
async def on_ready():
    print(f"Logado como {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizado {len(synced)} comandos")
    except Exception as e:
        print(e)

@bot.tree.command(name="setup_loja", description="Posta a loja")
async def setup_loja(interaction):
    embed = discord.Embed(
        title="SYSTEM STORE - NITRO",
        description="Nitro 1 Mes - R$ 25,00\nClique no botao para comprar",
        color=0x0099FF
    )
    await interaction.response.send_message(embed=embed, view=ComprarView())

@bot.tree.command(name="comprar", description="Comprar Nitro")
async def comprar_cmd(interaction):
    await interaction.response.defer(ephemeral=True)
    await gerar_pix(interaction)

bot.run(DISCORD_TOKEN)
