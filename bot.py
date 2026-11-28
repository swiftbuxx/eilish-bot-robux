import os
import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ===== TABELAS ANOKY'AI MARKET =====
TABELA_GAMEPASS = {
    100: 5.50, 200: 10.00, 300: 14.50, 400: 19.00, 500: 23.50,
    600: 28.00, 700: 32.50, 800: 37.00, 900: 41.50, 1000: 46.00
}
TABELA_SEM_TAXA = {
    100: 4.49, 200: 7.98, 300: 11.47, 400: 14.96, 500: 18.45,
    600: 21.94, 700: 25.43, 800: 28.92, 900: 32.41, 1000: 35.90
}
TABELA_PLUS = {
    100: 5.90, 200: 11.90, 300: 16.90, 400: 21.90, 500: 26.90,
    600: 30.90, 700: 36.90, 800: 40.90, 900: 45.90, 1000: 52.90
}

def robux_para_reais(robux):
    return 1 + (robux * 0.045)
PREÇOS = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]

# ===== CALCULADORA NOVA - LAYOUT DA FOTO =====
class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            com_taxa = TABELA_GAMEPASS.get(q, q * 0.046)
            sem_taxa = TABELA_SEM_TAXA.get(q, q * 0.0359)
            await interaction.response.send_message(
                f"🎫 **Robux por Game Pass**\n{q} Robux\n\n✅ **Sem Taxa:** R${sem_taxa:.2f}\n🎫 **Com Taxa:** R${com_taxa:.2f}\n✦ anoky'ai market",
                ephemeral=True
            )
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

class CalculadoraLayout(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)
        c1 = discord.ui.Container(accent_color=discord.Color.red())
        c1.add_item(discord.ui.TextDisplay("☀️ **Calculadora de Robux**"))
        c1.add_item(discord.ui.TextDisplay("Consulte os valores e simule a sua compra de forma rápida e segura."))
        c1.add_item(discord.ui.Separator())
        c1.add_item(discord.ui.TextDisplay("☀️ **Robux por Game Pass**"))
        c1.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte os valores com e sem taxa."))
        btn1 = discord.ui.Button(label="⠀⠀⠀⠀Calcular⠀⠀⠀⠀", style=discord.ButtonStyle.secondary, custom_id="btn_gamepass")
        btn1.callback = self.btn_gamepass_callback
        c1.add_item(discord.ui.ActionRow(btn1))
        self.add_item(c1)

        c2 = discord.ui.Container(accent_color=discord.Color.red())
        c2.add_item(discord.ui.TextDisplay("☀️ **Robux via Pluss**"))
        c2.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte o valor via Pluss."))
        c2.add_item(discord.ui.TextDisplay("Equipe anoky'ai market | Selecione uma das opções abaixo para iniciar a simulação"))
        btn2 = discord.ui.Button(label="⠀⠀⠀⠀Calcular⠀⠀⠀⠀", style=discord.ButtonStyle.secondary, custom_id="btn_pluss")
        btn2.callback = self.btn_pluss_callback
        c2.add_item(discord.ui.ActionRow(btn2))
        self.add_item(c2)

    async def btn_gamepass_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalGamePass())
    async def btn_pluss_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalPluss())

# ===== LOJA =====
class LojaSelect(discord.ui.Select):
    def __init__(self):
        options = []
        for valor in PREÇOS:
            preço = TABELA_GAMEPASS[valor]
            options.append(discord.SelectOption(label=f"{valor} Robux - R$ {preço:.2f}", value=str(valor), emoji="💎"))
        super().__init__(placeholder="Escolha qual opção deseja comprar...", options=options, min_values=1, max_values=1)
    async def callback(self, interaction: discord.Interaction):
        robux = int(self.values[0])
        preço = TABELA_GAMEPASS[robux]
        embed = discord.Embed(title="💜 anoky'ai market | Pedido", color=0xA020F0)
        embed.description = f"Você escolheu **{robux} Robux** por **R$ {preço:.2f}** 💎\n\nAbra um ticket com `!ticket` e manda esse print pra finalizar! ♡"
        await interaction.response.send_message(embed=embed, ephemeral=True)

class LojaView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(LojaSelect())

@bot.command()
async def loja(ctx):
    embed = discord.Embed(title="💜 anoky'ai market | Loja de Robux", color=0xA020F0)
    embed.description = "**Bem-vindo(a) à anoky'ai market!** 💜\n\n✨ Robux barato, rápido e seguro!\n\n💎 **Tabela de Preços:**\n"
    for valor in PREÇOS:
        embed.description += f"• **{valor} Robux** - R$ {TABELA_GAMEPASS[valor]:.2f}\n"
    embed.description += "\n♡ Escolha abaixo quanto você quer comprar!"
    await ctx.send(embed=embed, view=LojaView())

# ===== TICKET / FECHAR =====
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
    permissoes = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        ctx.author: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
    }
    canal = await guild.create_text_channel(f"ticket-{ctx.author.name}", category=categoria, overwrites=permissoes)
    embed = discord.Embed(title="💜 anoky'ai market | Ticket", color=0xA020F0)
    embed.description = f"Olá {ctx.author.mention}! 💜\n\nFala o que você quer comprar que a gente te atende rapidinho!"
    await canal.send(embed=embed, view=FecharView())
    await ctx.send(f"✅ Ticket criado! Vai lá: {canal.mention}", delete_after=10)

@bot.command()
async def fechar(ctx):
    await ctx.send("🔒 Fechando esse ticket em 3 segundos...")
    await asyncio.sleep(3)
    try:
        await ctx.channel.delete()
    except:
        await ctx.send("Não consegui apagar, me dá permissão de Administrador!")

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(CalculadoraLayout())

@bot.command()
async def calculadora(ctx):
    await ctx.send(view=CalculadoraLayout())

TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)
