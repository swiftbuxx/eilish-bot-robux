import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import discord
from discord.ext import commands
from discord.ui import View, Select

# Isso aqui faz o Render achar que é um site e não desligar
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot online!")
    def log_message(self, *args):
        pass

def keep_alive():
    port = int(os.getenv("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

keep_alive()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

class MenuPrincipal(Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Robux", description="Querendo adquirir seus Robux? Clique aqui.", emoji="🪙", value="robux"),
            discord.SelectOption(label="Gamepass", description="Querendo adquirir sua Gamepass? Clique aqui.", emoji="🌟", value="gamepass"),
        ]
        super().__init__(placeholder="Escolha qual opção deseja comprar...", options=options, custom_id="menu_principal")

    async def callback(self, interaction: discord.Interaction):
        escolha = self.values[0]
        guild = interaction.guild
        usuario = interaction.user
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            usuario: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        }
        canal = await guild.create_text_channel(name=f"ticket-{usuario.name}", overwrites=overwrites)
        if escolha == "robux":
            texto = "Você escolheu **Robux**!\n\nMe fala quantos Robux você quer que eu te passo o PIX e o valor.\n\n**Tabela:**\n100 = R$ 5,50\n200 = R$ 10,00\n300 = R$ 14,50\n400 = R$ 19,00\n500 = R$ 23,50\n600 = R$ 28,00\n700 = R$ 32,50\n800 = R$ 37,00\n900 = R$ 41,50\n1000 = R$ 46,00"
        else:
            texto = "Você escolheu **Gamepass**!\n\nMe manda o link da sua Gamepass que eu te passo o valor e o PIX."
        embed = discord.Embed(title="🎫 TICKET DE COMPRA", description=texto, color=0x000080)
        await canal.send(f"{usuario.mention}", embed=embed)
        await interaction.response.send_message(f"Ticket criado! Vai pra {canal.mention}", ephemeral=True)

class ViewPrincipal(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(MenuPrincipal())

@bot.command()
async def loja(ctx):
    embed = discord.Embed(
        title="➤ TICKET DE COMPRA",
        description="📌 Os robux seram entregues o mais rápido possível, após a sua compra!\n\n**• Como Comprar:**\n➔ Selecione o produto que deseja.\n➔ Aguarde um atendente entrar em contato com você no chat do ticket criado.\n\n**• TABELA DE PREÇOS:**\n100 Robux - R$ 5,50\n200 Robux - R$ 10,00\n300 Robux - R$ 14,50\n400 Robux - R$ 19,00\n500 Robux - R$ 23,50\n600 Robux - R$ 28,00\n700 Robux - R$ 32,50\n800 Robux - R$ 37,00\n900 Robux - R$ 41,50\n1000 Robux - R$ 46,00\n\n🛒 | Para estar criando um ticket, basta selecionar a opção de acordo com o que deseja comprar.",
        color=0x000080
    )
    embed.set_footer(text="Billie's Market | Todos os direitos Reservados")
    await ctx.send(embed=embed, view=ViewPrincipal())

@bot.event
async def on_ready():
    print(f"Online como {bot.user}")

bot.run(TOKEN)
