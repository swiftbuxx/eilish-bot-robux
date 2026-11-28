import os
import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
bot = commands.Bot(command_prefix="!", intents=intents)

TABELA_GAMEPASS = {100: 5.50, 200: 10.00, 300: 14.50, 400: 19.00, 500: 23.50, 600: 28.00, 700: 32.50, 800: 37.00, 900: 41.50, 1000: 46.00}
TABELA_SEM_TAXA = {100: 4.49, 200: 7.98, 300: 11.47, 400: 14.96, 500: 18.45, 600: 21.94, 700: 25.43, 800: 28.92, 900: 32.41, 1000: 35.90}
TABELA_PLUS = {100: 5.90, 200: 11.90, 300: 16.90, 400: 21.90, 500: 26.90, 600: 30.90, 700: 36.90, 800: 40.90, 900: 45.90, 1000: 52.90}
PREÇOS = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]

class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            com_taxa = TABELA_GAMEPASS.get(q, q * 0.046)
            sem_taxa = TABELA_SEM_TAXA.get(q, q * 0.0359)
            await interaction.response.send_message(f"🎫 **Robux por Game Pass**\n{q} Robux\n\n✅ **Sem Taxa:** R${sem_taxa:.2f}\n🎫 **Com Taxa:** R${com_taxa:.2f}\n✦ anoky'ai market", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ModalPluss(discord.ui.Modal, title="Robux via Pluss"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            total = TABELA_PLUS.get(q, q * 0.0529)
            await interaction.response.send_message(f"💠 **Robux via Pluss**\n{q} Robux = **R${total:.2f}**\n✦ anoky'ai market", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

# ===== IGUAL O MODELO, SÓ MUDA COR E NOME =====
class CalculadoraLayout(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)
        c = discord.ui.Container(accent_color=discord.Color.from_rgb(0, 0, 139)) # AZUL ESCURO - era amarelo
        c.add_item(discord.ui.TextDisplay("🧮 **Calculadora de Robux**"))
        c.add_item(discord.ui.TextDisplay("Descubra quanto custa uma quantidade de Robux ou quantos Robux você consegue comprar."))
        c.add_item(discord.ui.Separator())
        c.add_item(discord.ui.TextDisplay("🔵 **Robux por Game Pass**"))
        c.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte os valores com e sem taxa."))
        btn1 = discord.ui.Button(label="calcular via pass", style=discord.ButtonStyle.secondary, emoji="🔵", custom_id="btn_pass")
        btn1.callback = self.btn_pass_callback
        c.add_item(discord.ui.ActionRow(btn1))
        c.add_item(discord.ui.Separator())
        c.add_item(discord.ui.TextDisplay("🔵 **Robux via Pluss**"))
        c.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte o valor via Pluss."))
        btn2 = discord.ui.Button(label="calcular via pluss", style=discord.ButtonStyle.secondary, emoji="🔵", custom_id="btn_pluss")
        btn2.callback = self.btn_pluss_callback
        c.add_item(discord.ui.ActionRow(btn2))
        c.add_item(discord.ui.Separator())
        c.add_item(discord.ui.TextDisplay("🌟 Equipe anoky'ai market | Selecione uma das opções acima para iniciar a simulação"))
        self.add_item(c)
    async def btn_pass_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalGamePass())
    async def btn_pluss_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalPluss())

class LojaSelect(discord.ui.Select):
    def __init__(self):
        options = [discord.SelectOption(label=f"{v} Robux - R$ {TABELA_GAMEPASS[v]:.2f}", value=str(v), emoji="💎") for v in PREÇOS]
        super().__init__(placeholder="Escolha qual opção deseja comprar...", options=options, min_values=1, max_values=1)
    async def callback(self, interaction: discord.Interaction):
        robux = int(self.values[0])
        await interaction.response.send_message(f"Você escolheu **{robux} Robux** por **R$ {TABELA_GAMEPASS[robux]:.2f}** 💎\nAbra um ticket com `!ticket` pra finalizar! ♡", ephemeral=True)
class LojaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(LojaSelect())
@bot.command()
async def loja(ctx):
    embed = discord.Embed(title="💜 anoky'ai market | Loja de Robux", color=0x00008B)
    embed.description = "**Bem-vindo(a) à anoky'ai market!** 💜\n\n💎 **Tabela de Preços:**\n"
    for v in PREÇOS:
        embed.description += f"• **{v} Robux** - R$ {TABELA_GAMEPASS[v]:.2f}\n"
    await ctx.send(embed=embed, view=LojaView())

class FecharView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Fechar Ticket", style=discord.ButtonStyle.danger, emoji="🔒")
    async def fechar_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🔒 Fechando esse ticket em 3 segundos...")
        await asyncio.sleep(3)
        try:
            await interaction.channel.delete()
        except:
            pass
@bot.command()
async def ticket(ctx):
    guild = ctx.guild
    categoria = discord.utils.get(guild.categories, name="🎫 Tickets")
    if not categoria:
        categoria = await guild.create_category("🎫 Tickets")
    permissoes = {guild.default_role: discord.PermissionOverwrite(read_messages=False), ctx.author: discord.PermissionOverwrite(read_messages=True, send_messages=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
    canal = await guild.create_text_channel(f"ticket-{ctx.author.name}", category=categoria, overwrites=permissoes)
    embed = discord.Embed(title="💜 anoky'ai market | Ticket", color=0x00008B)
    embed.description = f"Olá {ctx.author.mention}! 💜\n\nFala o que você quer comprar!"
    await canal.send(embed=embed, view=FecharView())
    await ctx.send(f"✅ Ticket criado! Vai lá: {canal.mention}", delete_after=10)
@bot.command()
async def fechar(ctx):
    await ctx.send("🔒 Fechando esse ticket em 3 segundos...")
    await asyncio.sleep(3)
    try:
        await ctx.channel.delete()
    except:
        pass

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(CalculadoraLayout())

@bot.command()
async def calculadora(ctx):
    await ctx.send(view=CalculadoraLayout())

bot.run(os.getenv("DISCORD_TOKEN"))
