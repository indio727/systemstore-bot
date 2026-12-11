import os
import discord
import mercadopago
from discord.ext import commands
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot online!")
    def log_message(self, *args):
        pass

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=keep_alive, daemon=True).start()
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
    resp = payment.get("response", {})
    pix_data = resp.get("point_of_interaction", {}).get("transaction_data", {})
    pix = pix_data.get("qr_code", "")
    if payment.get("status") != 201:
        await interaction.followup.send("Erro ao gerar PIX", ephemeral=True)
        return
    embed = discord.Embed(
    title="Pagamento via PIX | SYSTEM STORE",
    description="Para concluir sua compra, realize o pagamento utilizando o código PIX abaixo.\n\nApós a confirmação do pagamento, seu produto será liberado automaticamente.",
    color=0x0099FF
    )
    embed.add_field(name="Produto", value="Nitro 1 Mês - R$ 25,00", inline=False)
    embed.add_field(name="Instruções", value="1. Copie o código PIX\n2. Abra o aplicativo do seu banco\n3. Realize o pagamento", inline=False)
    embed.set_footer(text="SYSTEM STORE • Pagamento seguro via PIX")
    import qrcode
    import io
    qr = qrcode.make(pix)
    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")
    buffer.seek(0)
    file = discord.File(buffer, filename="pix.png")
    embed.set_image(url="attachment://pix.png")
    embed.add_field(name="PIX Copia e Cola", value="Escaneia o QR ou copia o código abaixo", inline=False)
    await interaction.followup.send(embed=embed, file=file, ephemeral=True)
    await interaction.followup.send(f"```\n{pix}\n```", ephemeral=True)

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
    bot.add_view(ComprarView())
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizado {len(synced)} comandos")
    except Exception as e:
        print(e)

@bot.tree.command(name="setup_loja", description="Posta a loja")
async def setup_loja(interaction):
    embed = discord.Embed(
    title="💎 SYSTEM STORE — NITRO",
    description="**Nitro 1 Mês — R$ 25,00**\n\n✅ Entrega automática\n✅ Ativação em até 5 minutos\n✅ Suporte rápido\n✅ Pagamento via PIX",
    color=0x0099FF
    )
    embed.add_field(name="💰 Preço", value="R$ 25,00", inline=False)
    embed.add_field(name="⚡ Entrega", value="Automática", inline=False)
    embed.add_field(name="🛒 Como comprar", value="Clique no botão abaixo para realizar o pagamento via PIX", inline=False)
    embed.set_image(url="https://cdn.discordapp.com/attachments/1107487284242170016/1581037869236101241/ad9ff843-6142-470e-915f-a20b2f4b929d.jpg")
    await interaction.response.send_message(embed=embed, view=ComprarView())

@bot.tree.command(name="comprar", description="Comprar Nitro")
async def comprar_cmd(interaction):
    await interaction.response.defer(ephemeral=True)
    await gerar_pix(interaction)

bot.run(DISCORD_TOKEN)
