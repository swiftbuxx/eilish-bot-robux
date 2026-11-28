import os
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ===== PREÇOS ANOKY'AI MARKET =====
# Tabela: 100 = 5.50, 200 = 10.00, 300 = 14.50 ... 1000 = 46.00
# Fórmula: Reais = 1 + (Robux * 0.045)
def robux_para_reais(robux):
    return 1 + (robux * 0.045)

def reais_para_robux(reais):
    return (reais - 1) / 0.045

PREÇOS = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")
    print("anoky'ai market online!")

# ===== LOJA / TICKET =====
class LojaSelect(discord.ui.Select):
    def __init__(self):
        options = []
        for valor in PREÇOS:
            preço = robux_para_reais(valor)
            options.append(discord.SelectOption(label=f"{valor} Robux - R$ {preço:.2f}", value=str(valor), emoji="💎"))
        super().__init__(placeholder="Escolha qual opção deseja comprar...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        robux = int(self.values[0])
        preço = robux_para_reais(robux)
        embed = discord.Embed(title="💜 anoky'ai market | Pedido", color=0xA020F0)
        embed.description = f"Você escolheu **{robux} Robux** por **R$ {preço:.2f}** 💎\n\n✨ **Como pagar?**\nPix - Envie para a chave que vamos te passar no ticket.\n\nAbra um ticket e mande esse print para finalizar sua compra! ♡"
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
        preço = robux_para_reais(valor)
        embed.description += f"• **{valor} Robux** - R$ {preço:.2f}\n"
    embed.description += "\n♡ Escolha abaixo quanto você quer comprar!\n✦ Qualquer dúvida, abra um ticket."
    await ctx.send(embed=embed, view=LojaView())

# ===== CALCULADORA =====
class RobuxParaReaisModal(discord.ui.Modal, title="Robux para Reais"):
    quantidade = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 1000", max_length=10)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            robux = float(str(self.quantidade.value).replace(",", "."))
            reais = robux_para_reais(robux)
            await interaction.response.send_message(f"💎 **{robux:.0f} Robux = R$ {reais:.2f}**\n✦ anoky'ai market", ephemeral=True)
        except:
            await interaction.response.send_message("❌ Digita só número, ex: 1000", ephemeral=True)

class ReaisParaRobuxModal(discord.ui.Modal, title="Reais para Robux"):
    valor = discord.ui.TextInput(label="Quantos Reais?", placeholder="Ex: 46", max_length=10)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            reais = float(str(self.valor.value).replace(",", "."))
            robux = reais_para_robux(reais)
            await interaction.response.send_message(f"💰 **R$ {reais:.2f} = {robux:.0f} Robux**\n✦ anoky'ai market", ephemeral=True)
        except:
            await interaction.response.send_message("❌ Digita só número, ex: 46", ephemeral=True)

class CalculadoraView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Robux Para Reais", style=discord.ButtonStyle.primary, emoji="💎")
    async def robux_reais(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RobuxParaReaisModal())

    @discord.ui.button(label="Reais Para Robux", style=discord.ButtonStyle.secondary, emoji="💲")
    async def reais_robux(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ReaisParaRobuxModal())

@bot.command()
async def calculadora(ctx):
    embed = discord.Embed(title="💜 anoky'ai market | Calculadora", color=0xA020F0)
    embed.description = "**Bem-vindo(a) à anoky'ai market!** 💜\n\nAqui você calcula rapidinho quanto vai pagar nos seus Robux.\n\n💎 **Como usar?**\nEscolha uma opção abaixo, digite o valor e pronto!\n\n✨ **Preços atualizados • Compra segura • Entrega rápida**\n\nQualquer dúvida, abre um ticket que a gente te ajuda! ♡"
    await ctx.send(embed=embed, view=CalculadoraView())

TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)
