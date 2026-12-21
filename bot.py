import discord
from discord.ext import commands
import os
import math
import asyncio
import random
import re
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import Flask
from threading import Thread

PRETO = 0x000000
TOKEN = os.getenv("DISCORD_TOKEN")
TZ_BR = ZoneInfo("America/Sao_Paulo")

def agora_br():
    return datetime.now(TZ_BR).strftime("%d/%m/%Y às %H:%M")

def agora_br_formatada():
    return datetime.now(TZ_BR).strftime("%d/%m/%Y às %H:%M")

app = Flask('')
@app.route('/')
def home():
    return "SD MARKET Bot Online!"

def run_flask():
    porta = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=porta)
Thread(target=run_flask, daemon=True).start()

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

ID_DONO = 1268687547026903285
ID_REGRAS = 1579181913690607709
ID_TERMOS = 1576338560246620181
ID_SORTEIO = 1579952146613407773
ID_PAINEL_SORTEIO = 1579960079166345378
ID_PAINEL_TICKET = 1583300100229435525
ID_CALC = 1577757952398331985
ID_ATENDIMENTO = 1577758128626208869
ID_ATENDENTE = 1577743073264279675
ID_CATEGORIA_TICKET = 1577759156516167690
ID_CATEGORIA_ENTREGA = 1577759226523160597
ID_AVALIACAO = 1577757991648624700
ID_ENTRADA = 1579246259229696000
ID_CARGO_AVALIACAO_PENDENTE = 1581432635610374174
CANAL_VENDAS = 1581421803882942626
ID_CALL_FIXA = 1583273476611903538
LINK_BANNER_ENTRADA = "https://cdn.discordapp.com/attachments/1577758128626208869/1579298368981565480/Cartao_de_luxo_Saint_DOr_em_prata_reluzente_1.png"
LINK_BANNER_CALC = "https://i.imgur.com/i3Tv8Ks.png"
LINK_FOTO_REGRAS = "https://cdn.discordapp.com/attachments/1571577834479165581/1583265891184025670/Banner_Futurista_Saint_Regras_1.png?ex=6b25c2c4&is=6b247144&hm=17d92134f381934cb5eb236cd23a5883837124f3a1d3b4f4cf8048d1e1279295"
LINK_BANNER_COMPRE = "https://i.imgur.com/2U9JpH4.png"
CHAVE_PIX_PADRAO = "2bfc7241-5699-438c-9de5-81f3b931171e"
LINK_PRINT_ENTREGA = "https://i.imgur.com/QRCODE.png"

EMOJI_PIX = "<:comprapix:1580366881716576348>"
EMOJI_ROBUX = "<:robux:1580366805069734079>"
ID_EMOJI_ROBUX = 1580366805069734079
ID_EMOJI_AVALIACAO = 1583268786289512579
EMOJI_AVALIACAO = "<:avaliacao:1583268786289512579>"

TABELA_GAMEPASS_COM_TAXA = {100: 4.60, 200: 9.20, 300: 13.80, 400: 18.40, 500: 23.00, 600: 27.60, 700: 32.20, 800: 36.80, 900: 41.40, 1000: 46.00}
TABELA_GAMEPASS_SEM_TAXA = {100: 3.70, 200: 7.40, 300: 11.10, 400: 14.80, 500: 18.50, 600: 22.20, 700: 25.90, 800: 29.60, 900: 33.30, 1000: 37.00}
TABELA_PLUS = {100: 4.80, 200: 9.60, 300: 14.40, 400: 19.20, 500: 24.00, 600: 28.80, 700: 33.60, 800: 38.40, 900: 43.20, 1000: 48.00}

info_ticket = {}
sorteios_ativos = {}

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_channels

# SÓ DE 50 EM 50
def validar_qtd(valor_str):
    try:
        q = int(valor_str)
    except:
        return None
    if q < 50 or q % 50 != 0:
        return -1
    return q

def _emv(id, valor):
    return f"{id}{len(valor):02d}{valor}"

def _crc16(payload):
    crc = 0xFFFF
    for b in payload.encode():
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return f"{crc:04X}"

def gerar_pix_copia_cola(chave, nome, cidade, valor):
    nome = nome[:25].upper()
    cidade = cidade[:15].upper()
    valor_txt = f"{valor:.2f}"
    gui = _emv("00", "br.gov.bcb.pix") + _emv("01", chave)
    payload = _emv("00", "02") + _emv("26", gui) + _emv("52", "0000") + _emv("53", "986") + _emv("54", valor_txt) + _emv("58", "BR") + _emv("59", nome) + _emv("60", cidade) + _emv("62", _emv("05", "***")) + "6304"
    return payload + _crc16(payload)

def calcular_valor_base(qtd_txt, metodo_txt):
    numeros = re.findall(r"\d+", str(qtd_txt))
    if not numeros:
        return None
    qtd = int(numeros[0])
    metodo = str(metodo_txt).lower()
    if "plus" in metodo:
        valor = TABELA_PLUS.get(qtd, round(qtd * 0.048, 2))
        nome_metodo = "Plus"
    elif "pass" in metodo or "game" in metodo:
        valor = TABELA_GAMEPASS_COM_TAXA.get(qtd, round(qtd * 0.046, 2))
        nome_metodo = "Game Pass"
    else:
        valor = TABELA_PLUS.get(qtd, round(qtd * 0.048, 2))
        nome_metodo = "Plus"
    return qtd, valor, nome_metodo

async def enviar_pv(cliente_obj, embed):
    if cliente_obj is None:
        return
    try:
        await cliente_obj.send(embed=embed)
    except:
        pass

# ================= CALCULADORA =================
class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux? (50, 100, 150...)", placeholder="Ex: 200", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        q = validar_qtd(self.qtd.value)
        if q is None:
            await interaction.response.send_message("Digita só número! Ex: 200", ephemeral=True)
            return
        if q == -1:
            await interaction.response.send_message("Só pode de 50 em 50! Ex: 50, 100, 150, 200...", ephemeral=True)
            return
        gamepass_criar = math.ceil(q / 0.70)
        taxa_robux = gamepass_criar - q
        com_taxa = TABELA_GAMEPASS_COM_TAXA.get(q, round(q * 0.046, 2))
        sem_taxa = TABELA_GAMEPASS_SEM_TAXA.get(q, round(q * 0.037, 2))
        com_txt = f"{com_taxa:.2f}".replace(".", ",")
        sem_txt = f"{sem_taxa:.2f}".replace(".", ",")
        embed = discord.Embed(title="CALCULADORA | SD MARKET", description=f"✦ Simulação de compra realizada!\n\n**GAME PASS**\n\n➤ **Robux que você quer receber:** {q} Robux\n➤ **Game Pass que precisa criar:** {gamepass_criar} Robux\n➤ **Taxa do Roblox (30%):** -{taxa_robux} Robux\n➤ **Você recebe:** {q} Robux (70%)\n\n**COM TAXA:** **R$ {com_txt}**\n**SEM TAXA:** **R$ {sem_txt}**\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed.set_footer(text="SD MARKET • Game Pass • Você recebe 70%")
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        await interaction.response.send_message(embed=embed, ephemeral=True)

class ModalPlus(discord.ui.Modal, title="Robux via Plus"):
    qtd = discord.ui.TextInput(label="Quantos Robux? (50, 100, 150...)", placeholder="Ex: 200", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        q = validar_qtd(self.qtd.value)
        if q is None:
            await interaction.response.send_message("Digita só número! Ex: 200", ephemeral=True)
            return
        if q == -1:
            await interaction.response.send_message("Só pode de 50 em 50! Ex: 50, 100, 150, 200...", ephemeral=True)
            return
        valor = TABELA_PLUS.get(q, round(q * 0.048, 2))
        valor_txt = f"{valor:.2f}".replace(".", ",")
        embed = discord.Embed(title="CALCULADORA | SD MARKET", description=f"✦ Simulação de compra realizada!\n\n**VIA PLUS**\n\n➤ **Robux que você quer receber:** {q} Robux\n➤ **Taxa do Roblox:** 0 Robux\n➤ **Você recebe:** {q} Robux (100%)\n\n**VALOR:** **R$ {valor_txt}**\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed.set_footer(text="SD MARKET • Plus • Você recebe 100%")
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        await interaction.response.send_message(embed=embed, ephemeral=True)

class ViewCalcUnificada(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Calcular Game Pass", style=discord.ButtonStyle.secondary, custom_id="btn_gamepass")
    async def btn_gamepass(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalGamePass())
    @discord.ui.button(label="Calcular Plus", style=discord.ButtonStyle.secondary, custom_id="btn_plus")
    async def btn_plus(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalPlus())

@bot.command()
async def calculadora(ctx):
    e1 = discord.Embed(title="CALCULADORA | SD MARKET", description="✦ Olá! Bem-vindo(a) à calculadora da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Consulte os valores e simule a sua compra de forma rápida e segura.\n➤ Escolha uma das opções abaixo para iniciar a simulação.\n\n**Robux por Game Pass**\n➤ Roblox fica com 30% - você recebe 70%\n➤ Ex: Pra receber 100, cria Game Pass de 143\n\n**Robux via Plus**\n➤ Sem taxa - você recebe 100%\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    e1.set_image(url=LINK_BANNER_CALC)
    await ctx.send(embed=e1, view=ViewCalcUnificada())

# ================= REGRAS =================
class ViewRegras(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Li e Aceito as Regras", style=discord.ButtonStyle.secondary, custom_id="btn_aceitar_regras")
    async def aceitar(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo = discord.utils.get(interaction.guild.roles, name="Membro")
        if not cargo:
            cargo = await interaction.guild.create_role(name="Membro")
        if cargo in interaction.user.roles:
            await interaction.response.send_message("Você já aceitou!", ephemeral=True)
            return
        await interaction.user.add_roles(cargo)
        await interaction.response.send_message("Regras aceitas! Acesso liberado!", ephemeral=True)

# ================= EVENTOS GERAIS =================
@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.channel.id == ID_AVALIACAO:
        cargo = message.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
        if cargo and cargo in message.author.roles:
            try:
                await message.author.remove_roles(cargo, reason="Cliente avaliou - SD MARKET")
            except:
                pass
        try:
            emoji = bot.get_emoji(ID_EMOJI_AVALIACAO)
            if emoji:
                await message.add_reaction(emoji)
            else:
                await message.add_reaction(EMOJI_AVALIACAO)
        except:
            pass
    await bot.process_commands(message)

@bot.event
async def on_member_join(member):
    cargo_membro = discord.utils.get(member.guild.roles, name="Membro")
    if not cargo_membro:
        try:
            cargo_membro = await member.guild.create_role(name="Membro")
        except:
            cargo_membro = None
    if cargo_membro:
        try:
            await member.add_roles(cargo_membro)
        except:
            pass
    canal_entrada = bot.get_channel(ID_ENTRADA)
    if not canal_entrada:
        return
    e = discord.Embed(title="SEJA BEM-VINDO(A) À SD MARKET!", description=f"✦ {member.mention}, é um prazer receber você em nossa comunidade! Somos uma loja especializada na venda de **Robux**, sempre buscando oferecer qualidade, segurança e um atendimento de excelência.\n\nAgradecemos por escolher fazer parte da nossa comunidade. Esperamos que se sinta à vontade, aproveite sua experiência e tenha ótimos momentos conosco.\n\n**SD MARKET — Sua confiança é a nossa prioridade.**\n\nSeja muito bem-vindo(a)! É um prazer ter você conosco!", color=PRETO)
    e.set_thumbnail(url=member.display_avatar.url)
    e.set_image(url=LINK_BANNER_ENTRADA)
    try:
        await canal_entrada.send(embed=e)
    except:
        pass

@bot.event
async def on_guild_channel_create(channel):
    guild = channel.guild
    cargo_membro = discord.utils.get(guild.roles, name="Membro")
    if not cargo_membro:
        return
    if isinstance(channel, discord.CategoryChannel):
        if channel.id in [ID_CATEGORIA_TICKET, ID_CATEGORIA_ENTREGA]:
            return
        try:
            await channel.set_permissions(guild.default_role, read_messages=False)
            await channel.set_permissions(cargo_membro, read_messages=True)
        except:
            pass
        return
    if channel.id in [ID_CATEGORIA_TICKET, ID_CATEGORIA_ENTREGA, ID_REGRAS, ID_ENTRADA, ID_TERMOS, ID_SORTEIO, ID_PAINEL_SORTEIO]:
        return
    if channel.name.startswith("ticket-") or channel.name.startswith("entrega-") or channel.name.startswith("aprovado-"):
        return
    try:
        await channel.edit(sync_permissions=False)
        await channel.set_permissions(guild.default_role, read_messages=False)
        await channel.set_permissions(cargo_membro, read_messages=True, send_messages=True)
    except:
        pass

# ================= SORTEIO =================
def parse_tempo_sorteio(texto):
    texto = texto.lower().strip().replace(" ", "")
    if texto.isdigit():
        return int(texto) * 86400, f"{texto} dia(s)"
    m = re.match(r"(\d+)([smhd])", texto)
    if not m:
        return None, None
    valor, unidade = int(m.group(1)), m.group(2)
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unidade]
    nomes = {"s": "segundo(s)", "m": "minuto(s)", "h": "hora(s)", "d": "dia(s)"}
    return valor * mult, f"{valor} {nomes[unidade]}"

class ViewSorteio(discord.ui.View):
    def __init__(self, sorteio_id="0"):
        super().__init__(timeout=None)
        self.sorteio_id = sorteio_id
    @discord.ui.button(label="Participar", style=discord.ButtonStyle.secondary, custom_id="btn_sorteio_participar")
    async def participar(self, interaction: discord.Interaction, button: discord.ui.Button):
        s = sorteios_ativos.get(self.sorteio_id)
        if not s:
            await interaction.response.send_message("Esse sorteio já acabou!", ephemeral=True)
            return
        cargo_membro = discord.utils.get(interaction.guild.roles, name="Membro")
        if cargo_membro and cargo_membro not in interaction.user.roles:
            await interaction.response.send_message("Você precisa aceitar as regras em #regras para participar!", ephemeral=True)
            return
        if interaction.user.id in s["participantes"]:
            s["participantes"].remove(interaction.user.id)
            await interaction.response.send_message("Você saiu do sorteio!", ephemeral=True)
        else:
            s["participantes"].append(interaction.user.id)
            await interaction.response.send_message("Você entrou no sorteio! Boa sorte!", ephemeral=True)
        try:
            embed = interaction.message.embeds[0]
            embed.set_footer(text=f"SD MARKET • {len(s['participantes'])} participantes • Termina em {s['tempo_txt']}")
            await interaction.message.edit(embed=embed)
        except:
            pass
    @discord.ui.button(label="Ver Participantes", style=discord.ButtonStyle.secondary, custom_id="btn_sorteio_ver_participantes")
    async def ver_participantes(self, interaction: discord.Interaction, button: discord.ui.Button):
        s = sorteios_ativos.get(self.sorteio_id)
        if not s:
            await interaction.response.send_message("Esse sorteio já acabou!", ephemeral=True)
            return
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(f"Tem **{len(s['participantes'])}** pessoas participando! Boa sorte!", ephemeral=True)
            return
        if not s["participantes"]:
            await interaction.response.send_message("Ninguém entrou ainda!", ephemeral=True)
            return
        lista = "\n".join([f"{i+1}. <@{uid}> (`{uid}`)" for i, uid in enumerate(s["participantes"])])
        embed = discord.Embed(title="PARTICIPANTES | SD MARKET", description=f"✦ Sorteio: **{s['premio']}**\n\n➤ **Total:** {len(s['participantes'])} participantes\n\n{lista}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def finalizar_sorteio(canal, msg_id, sorteio_id):
    s = sorteios_ativos.get(sorteio_id)
    if not s:
        return
    await asyncio.sleep(s["segundos"])
    s = sorteios_ativos.pop(sorteio_id, None)
    if not s:
        return
    try:
        msg = await canal.fetch_message(msg_id)
    except:
        return
    if not s["participantes"]:
        embed = discord.Embed(title="SORTEIO ENCERRADO | SD MARKET", description=f"✦ Sorteio finalizado!\n\n➤ **Prêmio:** {s['premio']}\n➤ Ninguém participou\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        await msg.edit(embed=embed, view=None)
        await canal.send("Ninguém participou do sorteio")
        return
    vencedores = random.sample(s["participantes"], min(s["qtd_vencedores"], len(s["participantes"])))
    mencoes = " ".join([f"<@{v}>" for v in vencedores])
    embed = discord.Embed(title="SORTEIO ENCERRADO | SD MARKET", description=f"✦ Sorteio finalizado!\n\n➤ **Prêmio:** {s['premio']}\n➤ **Vencedor(es):** {mencoes}\n\n──── ✦\nParabéns! Abra um ticket para resgatar seu prêmio.\n\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    embed.set_footer(text="SD MARKET • Obrigado por participar!")
    await msg.edit(embed=embed, view=None)
    await canal.send(f"Parabéns {mencoes}! Você ganhou **{s['premio']}**!\nAbra um ticket para resgatar seu prêmio!")

class ModalCriarSorteio(discord.ui.Modal, title="Criar Sorteio - SD MARKET"):
    robux = discord.ui.TextInput(label="Quantos Robux? (prêmio)", placeholder="Ex: 100", max_length=6, required=True)
    dias = discord.ui.TextInput(label="Quantos dias vai durar?", placeholder="Ex: 1 = 1 dia", max_length=5, required=True)
    ganhadores = discord.ui.TextInput(label="Quantos ganhadores?", placeholder="Ex: 1", max_length=2, required=True)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            qtd_robux = int(self.robux.value)
            qtd_ganhadores = int(self.ganhadores.value)
        except:
            await interaction.response.send_message("Coloca só número em Robux e Ganhadores!", ephemeral=True)
            return
        segundos, tempo_txt = parse_tempo_sorteio(self.dias.value)
        if segundos is None:
            await interaction.response.send_message("Dia inválido! Coloca só o número, ex: 1", ephemeral=True)
            return
        premio = f"{qtd_robux} Robux"
        sorteio_id = str(interaction.id)
        sorteios_ativos[sorteio_id] = {"premio": premio, "qtd_vencedores": qtd_ganhadores, "participantes": [], "segundos": segundos, "tempo_txt": tempo_txt, "canal_id": ID_SORTEIO, "autor": interaction.user.id}
        canal_sorteio = bot.get_channel(ID_SORTEIO)
        if not canal_sorteio:
            await interaction.response.send_message("Canal de sorteio não encontrado!", ephemeral=True)
            return
        embed = discord.Embed(title="SORTEIO | SD MARKET", description=f"✦ Novo sorteio na área!\n\n➤ **Prêmio:** {premio}\n➤ **Ganhadores:** {qtd_ganhadores}\n➤ **Termina em:** {tempo_txt}\n\n──── ✦\n**Requisitos para participar:**\n➤ Aceitar as regras\n➤ Estar no servidor\n\n──── ✦\nClique no botão **Participar** para entrar!\nClique em **Ver Participantes** para ver quantos já entraram.\n\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed.set_footer(text=f"SD MARKET • 0 participantes • Termina em {tempo_txt}")
        msg = await canal_sorteio.send(embed=embed, view=ViewSorteio(sorteio_id))
        sorteios_ativos[sorteio_id]["msg_id"] = msg.id
        bot.loop.create_task(finalizar_sorteio(canal_sorteio, msg.id, sorteio_id))
        await interaction.response.send_message(f"Sorteio criado no {canal_sorteio.mention}! Prêmio: **{premio}** por **{tempo_txt}**", ephemeral=True)

class ViewPainelSorteio(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Criar Sorteio", style=discord.ButtonStyle.secondary, custom_id="btn_criar_sorteio")
    async def criar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode criar sorteio!", ephemeral=True)
            return
        await interaction.response.send_modal(ModalCriarSorteio())

@bot.command(name="painelsorteio")
async def cmd_painelsorteio(ctx):
    try:
        await ctx.message.delete()
    except:
        pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    canal_painel = bot.get_channel(ID_PAINEL_SORTEIO)
    if not canal_painel:
        await ctx.send("Canal do painel não encontrado!", delete_after=5)
        return
    embed = discord.Embed(title="SORTEIOS | SD MARKET", description="✦ Olá! Bem-vindo(a) aos sorteios da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Participe para concorrer a Robux!\n➤ Fique de olho nos sorteios ativos.\n\n──── ✦\n**Requisitos para participar:**\n➤ Aceitar as regras em #regras\n➤ Estar no servidor durante o sorteio\n\n**Para a equipe:**\n➤ Clique em **Criar Sorteio**\n➤ Preencha: Robux, Dias e Ganhadores\n➤ O sorteio vai aparecer automaticamente no canal de sorteio\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    await canal_painel.send(embed=embed, view=ViewPainelSorteio())
    await ctx.send(f"Painel de sorteio enviado para {canal_painel.mention}!", delete_after=5)

@bot.command(name="sortear")
async def cmd_sortear(ctx):
    try:
        await ctx.message.delete()
    except:
        pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    for sid, s in list(sorteios_ativos.items()):
        if s["canal_id"] == ID_SORTEIO:
            s["segundos"] = 1
            await ctx.send("Sorteando agora...", delete_after=5)
            return
    await ctx.send("Nenhum sorteio ativo!", delete_after=5)

@bot.command(name="clear")
async def cmd_clear(ctx, qtd: int = 10):
    try:
        await ctx.message.delete()
    except:
        pass
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    if qtd > 100:
        qtd = 100
    await ctx.channel.purge(limit=qtd+1)
    await ctx.send(f"{qtd} mensagens apagadas!", delete_after=3)

@bot.command(name="limpar")
async def cmd_limpar(ctx, qtd: int = 10):
    await cmd_clear(ctx, qtd)

# ================= TICKET - SÓ BOTÃO FECHAR =================
class ViewControleTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Fechar Ticket", style=discord.ButtonStyle.secondary, custom_id="btn_fechar_ticket_novo")
    async def fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            dados = info_ticket.get(interaction.channel.id, {})
            dono = dados.get("cliente_obj")
            if not dono or interaction.user.id != dono.id:
                await interaction.response.send_message("Só a equipe ou o dono do ticket pode fechar!", ephemeral=True)
                return
        await interaction.response.send_message("Fechando ticket em 5 segundos...", ephemeral=True)
        await asyncio.sleep(5)
        try:
            await interaction.channel.delete()
        except:
            pass

# --- MODAIS DO MENU - SEM CAMPO DE NICK ---
class ModalCompraTicket(discord.ui.Modal):
    def __init__(self, metodo_padrao="Plus", titulo="Comprar Robux - SD MARKET"):
        super().__init__(title=titulo)
        self.metodo_padrao = metodo_padrao
        self.quantidade = discord.ui.TextInput(label="Quantidade (só de 50 em 50)", placeholder="Ex: 200", required=True, max_length=6)
        self.metodo = discord.ui.TextInput(label="Método - Plus ou Game Pass?", placeholder="Ex: Plus", required=True, default=metodo_padrao)
        self.add_item(self.quantidade)
        self.add_item(self.metodo)
    async def on_submit(self, interaction: discord.Interaction):
        q = validar_qtd(self.quantidade.value)
        if q is None:
            await interaction.response.send_message("Digita só número! Ex: 200", ephemeral=True)
            return
        if q == -1:
            await interaction.response.send_message("Só pode de 50 em 50! Ex: 50, 100, 150, 200, 250...", ephemeral=True)
            return
        guild = interaction.guild
        for ch in guild.text_channels:
            if ch.topic and f"ID:{interaction.user.id}" in ch.topic:
                await interaction.response.send_message(f"Você já tem um ticket aberto: {ch.mention}", ephemeral=True)
                return
        nick_automatico = interaction.user.display_name
        categoria = bot.get_channel(ID_CATEGORIA_TICKET)
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        cargo = guild.get_role(ID_ATENDENTE)
        if cargo:
            overwrites[cargo] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        canal = await guild.create_text_channel(f"ticket-{interaction.user.name.lower()}", category=categoria, overwrites=overwrites, topic=f"ID:{interaction.user.id} | Compra | {nick_automatico} | {self.quantidade.value} | {self.metodo.value}")
        calc = calcular_valor_base(self.quantidade.value, self.metodo.value)
        if calc:
            qtd_num, valor_float, nome_metodo = calc
            valor_txt = f"{valor_float:.2f}".replace(".", ",")
        else:
            valor_float = 0.0
            valor_txt = "A confirmar"
            nome_metodo = self.metodo.value
        info_ticket[canal.id] = {"cliente_mention": interaction.user.mention, "nick": nick_automatico, "quantidade": self.quantidade.value, "metodo": self.metodo.value, "valor": valor_txt, "valor_float": valor_float, "cliente_obj": interaction.user, "tipo": "COMPRA", "atendente_id": None}
        embed = discord.Embed(title="TICKET DE COMPRA | SD MARKET", description=f"✦ Obrigado por escolher a **SD MARKET**, {interaction.user.mention}!\n\nÉ um prazer ter você aqui. Seu pedido foi registrado com sucesso, confira abaixo:\n\n➤ **Nick no Roblox:** {nick_automatico}\n➤ **Quantidade que você quer receber:** {self.quantidade.value} Robux\n➤ **Método:** {nome_metodo}\n➤ **Valor a pagar:** R$ {valor_txt}\n\nAguarde um atendente, nossa equipe já vai te atender e gerar seu PIX.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        await canal.send(embed=embed, view=ViewControleTicket())
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_atend = discord.Embed(title="Novo ticket - COMPRA", description=f"**Novo ticket!** {canal.mention}\n\n➤ **Cliente:** {interaction.user.mention}\n➤ **Nick:** {nick_automatico}\n➤ **Qtd:** {self.quantidade.value} Robux\n➤ **Método:** {nome_metodo}\n➤ **Valor:** R$ {valor_txt}", color=PRETO)
            await canal_atend.send(embed=embed_atend)
        await interaction.response.send_message(f"Ticket criado! Vá para {canal.mention}", ephemeral=True)

class ModalGamepass(discord.ui.Modal, title="Comprar Gamepass - SD MARKET"):
    gamepass = discord.ui.TextInput(label="Qual Gamepass você quer?", placeholder="Ex: Gamepass de 1000 Robux / Link do jogo", required=True)
    quantidade = discord.ui.TextInput(label="Quantidade (só de 50 em 50)", placeholder="Ex: 200", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        q = validar_qtd(self.quantidade.value)
        if q is None:
            await interaction.response.send_message("Digita só número! Ex: 200", ephemeral=True)
            return
        if q == -1:
            await interaction.response.send_message("Só pode de 50 em 50! Ex: 50, 100, 150, 200...", ephemeral=True)
            return
        guild = interaction.guild
        for ch in guild.text_channels:
            if ch.topic and f"ID:{interaction.user.id}" in ch.topic:
                await interaction.response.send_message(f"Você já tem um ticket aberto: {ch.mention}", ephemeral=True)
                return
        nick_automatico = interaction.user.display_name
        categoria = bot.get_channel(ID_CATEGORIA_TICKET)
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        cargo = guild.get_role(ID_ATENDENTE)
        if cargo:
            overwrites[cargo] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        canal = await guild.create_text_channel(f"ticket-{interaction.user.name.lower()}", category=categoria, overwrites=overwrites, topic=f"ID:{interaction.user.id} | Gamepass | {nick_automatico} | {self.quantidade.value}")
        calc = calcular_valor_base(self.quantidade.value, "Game Pass")
        if calc:
            qtd_num, valor_float, nome_metodo = calc
            valor_txt = f"{valor_float:.2f}".replace(".", ",")
        else:
            valor_float = 0.0
            valor_txt = "A confirmar"
        info_ticket[canal.id] = {"cliente_mention": interaction.user.mention, "nick": nick_automatico, "quantidade": self.quantidade.value, "metodo": "Game Pass", "valor": valor_txt, "valor_float": valor_float, "cliente_obj": interaction.user, "tipo": "GAMEPASS", "atendente_id": None}
        embed = discord.Embed(title="TICKET GAMEPASS | SD MARKET", description=f"✦ Obrigado por escolher a **SD MARKET**, {interaction.user.mention}!\n\n➤ **Nick:** {nick_automatico}\n➤ **Gamepass:** {self.gamepass.value}\n➤ **Quantidade:** {self.quantidade.value} Robux\n➤ **Valor a pagar:** R$ {valor_txt}\n\nAguarde um atendente.\n\n──── ✦\nSD MARKET", color=PRETO)
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        await canal.send(embed=embed, view=ViewControleTicket())
        await interaction.response.send_message(f"Ticket criado! Vá para {canal.mention}", ephemeral=True)

class ModalSuporte(discord.ui.Modal, title="Suporte - SD MARKET"):
    assunto = discord.ui.TextInput(label="Qual é o assunto?", placeholder="Ex: Dúvida sobre entrega", required=True)
    duvida = discord.ui.TextInput(label="Descreva sua dúvida", placeholder="Explica aqui o que aconteceu...", style=discord.TextStyle.paragraph, required=True)
    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        for ch in guild.text_channels:
            if ch.topic and f"ID:{interaction.user.id}" in ch.topic:
                await interaction.response.send_message(f"Você já tem um ticket aberto: {ch.mention}", ephemeral=True)
                return
        categoria = bot.get_channel(ID_CATEGORIA_TICKET)
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        cargo = guild.get_role(ID_ATENDENTE)
        if cargo:
            overwrites[cargo] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        canal = await guild.create_text_channel(f"ticket-{interaction.user.name.lower()}", category=categoria, overwrites=overwrites, topic=f"ID:{interaction.user.id} | Suporte | {self.assunto.value}")
        info_ticket[canal.id] = {"cliente_mention": interaction.user.mention, "nick": interaction.user.display_name, "quantidade": "Suporte", "metodo": "Suporte", "valor": "0,00", "valor_float": 0.0, "cliente_obj": interaction.user, "tipo": "SUPORTE", "atendente_id": None}
        embed = discord.Embed(title="TICKET DE SUPORTE | SD MARKET", description=f"✦ Olá {interaction.user.mention}!\n\n➤ **Assunto:** {self.assunto.value}\n➤ **Dúvida:** {self.duvida.value}\n\nAguarde um atendente, já vamos te ajudar.\n\n──── ✦\nSD MARKET", color=PRETO)
        await canal.send(embed=embed, view=ViewControleTicket())
        await interaction.response.send_message(f"Ticket de suporte criado! Vá para {canal.mention}", ephemeral=True)

# --- MENU ---
class SelectPainelTicket(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Robux via Plus", description="Comprar Robux sem taxa - recebe 100%", value="robux_plus"),
            discord.SelectOption(label="Robux via Game Pass", description="Comprar Robux por Game Pass - recebe 70%", value="robux_gamepass"),
            discord.SelectOption(label="Gamepass", description="Comprar um Gamepass específico", value="gamepass"),
            discord.SelectOption(label="Suporte / Dúvidas", description="Falar com a equipe / tirar dúvida", value="suporte"),
        ]
        super().__init__(placeholder="Selecione uma opção...", min_values=1, max_values=1, options=options, custom_id="select_painel_ticket_novo")
    async def callback(self, interaction: discord.Interaction):
        escolha = self.values[0]
        if escolha == "robux_plus":
            await interaction.response.send_modal(ModalCompraTicket(metodo_padrao="Plus", titulo="Robux via Plus - SD MARKET"))
        elif escolha == "robux_gamepass":
            await interaction.response.send_modal(ModalCompraTicket(metodo_padrao="Game Pass", titulo="Robux via Game Pass - SD MARKET"))
        elif escolha == "gamepass":
            await interaction.response.send_modal(ModalGamepass())
        elif escolha == "suporte":
            await interaction.response.send_modal(ModalSuporte())

class ViewPainelTicketNovo(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelectPainelTicket())

def embed_painel_ticket():
    embed = discord.Embed(title="TICKET DE COMPRA | SD MARKET", description="✦ Seja bem-vindo(a) à **SD MARKET**!\nSelecione uma opção abaixo para abrir seu ticket e aguarde um atendente.\n\n➤ **Antes de pedir:**\n➤ **# preços** — tabela de valores\n➤ **# calculadora** — simule o valor dos Robux\n\n➤ **Robux via Plus** — sem taxa, recebe 100%\n➤ **Robux via Game Pass** — recebe 70%\n➤ **Gamepass** — comprar um Gamepass específico\n➤ **Suporte / Dúvidas** — falar com a equipe\n\nApós a confirmação do pedido, nossa equipe dará continuidade e fará sua entrega dentro do prazo.\n\n───── ✦\n**SD MARKET**\n*Sua confiança, nossa prioridade.*", color=PRETO)
    embed.set_image(url=LINK_BANNER_COMPRE)
    embed.set_footer(text="SD MARKET • Copyright - Todos os direitos reservados")
    return embed

@bot.command(name="painelticket")
async def cmd_painelticket(ctx):
    if ctx.author.id != ID_DONO:
        await ctx.send("Só o dono pode usar!", delete_after=5)
        return
    try:
        await ctx.message.delete()
    except:
        pass
    canal = ctx.channel
    async for m in canal.history(limit=20):
        try:
            await m.delete()
        except:
            pass
    await canal.send(embed=embed_painel_ticket(), view=ViewPainelTicketNovo())
    await ctx.send(f"Painel novo enviado aqui em {canal.mention}!", delete_after=5)

@bot.command(name="compre")
async def cmd_compre(ctx):
    await cmd_painelticket(ctx)

class ViewPixCopiaCola(discord.ui.View):
    def __init__(self, copia_cola, chave_pix):
        super().__init__(timeout=None)
        self.copia_cola = copia_cola
        self.chave_pix = chave_pix
    @discord.ui.button(label="Copiar Chave PIX", style=discord.ButtonStyle.secondary, custom_id="btn_copiar_pix_chave")
    async def copiar_chave(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"{self.chave_pix}", ephemeral=True)

# ================= FUNÇÃO DE VENDAS - DATA/HORA CERTA =================
async def enviar_para_vendas(membro, quantidade, metodo, valor_float):
    canal_vendas = bot.get_channel(CANAL_VENDAS)
    if canal_vendas is None:
        return
    if not valor_float or valor_float == 0:
        calc = calcular_valor_base(quantidade, metodo)
        if calc:
            _, valor_float, _ = calc
        else:
            valor_float = 0.0
    valor_txt = f"R$ {valor_float:.2f}".replace(".", ",")
    pedido_id = str(uuid.uuid4())
    payment_id = str(random.randint(1900000000000, 1999999999999))
    data_certa = agora_br_formatada()
    embed = discord.Embed(
        title="Compra aprovada com sucesso",
        description=f"**Produtos adquiridos**\n`1x - {quantidade} - {str(metodo).upper()}`\n\n**Valor pago**\n{valor_txt}\n\n**Avaliação**\nNenhuma avaliação\n\nPedido: {pedido_id} | Payment: {payment_id} | {data_certa}",
        color=PRETO
    )
    embed.set_author(name=membro.display_name, icon_url=membro.display_avatar.url)
    embed.set_thumbnail(url=membro.display_avatar.url)
    await canal_vendas.send(content=f"{membro.mention}", embed=embed)

# ================= TICKET APROVADO - SÓ RESUMO =================
async def mover_para_entrega(channel):
    dados = info_ticket.get(channel.id, {})
    if channel.id in info_ticket:
        info_ticket[channel.id]["status"] = "APROVADO"
    qtd_txt = dados.get("quantidade", "Não informado")
    metodo_txt = dados.get("metodo", "Não informado")
    valor_txt = dados.get("valor", "A confirmar")
    cliente_obj = dados.get("cliente_obj", None)
    try:
        numeros = re.findall(r"\d+", str(qtd_txt))
        qtd_num = numeros[0] if numeros else "0"
        metodo_limpo = "via-plus" if "PLUS" in str(metodo_txt).upper() else "via-gamepass"
        novo_nome = f"aprovado-{qtd_num}-robux-{metodo_limpo}"
        await channel.edit(name=novo_nome)
    except:
        pass
    categoria_aprovado = bot.get_channel(ID_CATEGORIA_ENTREGA)
    if categoria_aprovado:
        try:
            await channel.edit(category=categoria_aprovado)
        except:
            pass
    try:
        await channel.purge(limit=100)
    except:
        pass
    embed = discord.Embed(
        title="TICKET APROVADO | SD MARKET",
        description=f"✦ Seu pagamento foi confirmado com sucesso!\n\n**RESUMO**\n➤ **Robux:** {qtd_txt}\n➤ **Método:** {metodo_txt}\n➤ **Valor pago:** R$ {valor_txt}\n➤ **Data:** {agora_br()}\n\n➤ Aguarde um moderador que ele irá pagar os robux.\n\n──── ✦\nSD MARKET",
        color=PRETO
    )
    embed.set_footer(text="SD MARKET • Ticket Aprovado")
    if cliente_obj is not None:
        try:
            embed.set_thumbnail(url=cliente_obj.display_avatar.url)
        except:
            pass
    await channel.send(embed=embed)
    # SEM PV AQUI - TICKET APROVADO NÃO MANDA PV

# ================= !pix @pessoa 23 =================
@bot.command(name="pix")
async def cmd_pix(ctx, *args):
    try:
        await ctx.message.delete()
    except:
        pass
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    membro = ctx.message.mentions[0] if ctx.message.mentions else None
    resto = [a for a in args if not a.startswith("<@")]
    valor = resto[0] if len(resto) >= 1 else None
    chave_pix = resto[1] if len(resto) >= 2 else CHAVE_PIX_PADRAO
    if membro is None:
        dados = info_ticket.get(ctx.channel.id, {})
        membro = dados.get("cliente_obj", ctx.author)
    valor_float = None
    if valor is None:
        dados_ticket = info_ticket.get(ctx.channel.id, {})
        if "valor_float" in dados_ticket:
            valor_float = dados_ticket["valor_float"]
        else:
            await ctx.send("Usa assim: `!pix @pessoa 23`", delete_after=10)
            return
    else:
        try:
            valor_float = float(valor.replace("R$", "").replace(" ", "").replace(",", "."))
        except:
            await ctx.send("Valor inválido! Ex: `!pix @pessoa 23`", delete_after=10)
            return
    valor_txt = f"R$ {valor_float:.2f}".replace(".", ",")
    if ctx.channel.id in info_ticket:
        info_ticket[ctx.channel.id]["valor"] = valor_txt
        info_ticket[ctx.channel.id]["valor_float"] = valor_float
    copia_cola = gerar_pix_copia_cola(chave_pix, "MARCOS VINICIOS", "SAO PAULO", valor_float)
    embed = discord.Embed(title="PAGAMENTO VIA PIX | SD MARKET", description=f"✦ Olá, **{membro.mention}**! Para concluir seu pedido, realize o pagamento pelos dados abaixo:\n\n➤ **Nome:** Marcos Vinicios\n➤ **Banco:** Mercado Pago\n➤ **Chave PIX:** `{chave_pix}`\n\n**VALOR A PAGAR:**\n# {valor_txt}\n\n**Após o pagamento, envie o comprovante neste ticket e aguarde a confirmação de um atendente.**\n\n✦ **SD MARKET — Sua confiança, nossa prioridade.**", color=PRETO)
    embed.set_thumbnail(url=membro.display_avatar.url)
    embed.set_footer(text="SD MARKET • Clique em Copiar Chave PIX")
    await ctx.send(embed=embed, view=ViewPixCopiaCola(copia_cola, chave_pix))
    # SEM PV - PIX NÃO MANDA PV

@bot.command(name="desconto")
async def cmd_desconto(ctx, porc: str = None):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("aprovado-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    if porc is None:
        await ctx.send("Usa assim: `!desconto 5`", delete_after=10)
        return
    try:
        porc_float = float(porc.replace("%", "").replace(",", "."))
    except:
        await ctx.send("Coloca só o número! Ex: `!desconto 5`", delete_after=10)
        return
    dados = info_ticket.get(ctx.channel.id, {})
    if not dados.get("quantidade"):
        await ctx.send("Não achei o pedido desse ticket!", delete_after=10)
        return
    resultado = calcular_valor_base(dados.get("quantidade"), dados.get("metodo"))
    if not resultado:
        await ctx.send("Não consegui ler a quantidade!", delete_after=10)
        return
    qtd, valor_base, nome_metodo = resultado
    desconto_valor = valor_base * (porc_float / 100)
    valor_final = valor_base - desconto_valor
    dados["valor"] = f"{valor_final:.2f}".replace(".", ",")
    dados["valor_float"] = valor_final
    dados["desconto"] = True
    info_ticket[ctx.channel.id] = dados
    valor_base_txt = f"{valor_base:.2f}".replace(".", ",")
    desconto_txt = f"{desconto_valor:.2f}".replace(".", ",")
    valor_final_txt = f"{valor_final:.2f}".replace(".", ",")
    embed = discord.Embed(title="DESCONTO APLICADO | SD MARKET", description=f"✦ Desconto aplicado!\n\n➤ **Pedido:** {qtd} Robux via {nome_metodo}\n➤ **Valor normal:** R$ {valor_base_txt}\n➤ **Desconto:** {porc_float:.0f}% (- R$ {desconto_txt})\n\n**VALOR FINAL:**\n# R$ {valor_final_txt}\n\n──── ✦\nSD MARKET", color=PRETO)
    await ctx.send(embed=embed)

# ================= !pago - MOVE + MANDA EM VENDAS =================
@bot.command(name="pago")
async def cmd_pago(ctx):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    dados = info_ticket.get(ctx.channel.id, {})
    membro = dados.get("cliente_obj", ctx.author)
    quantidade = dados.get("quantidade", "Robux")
    metodo = dados.get("metodo", "PLUS")
    valor_float = dados.get("valor_float", 0)
    if not valor_float:
        calc = calcular_valor_base(quantidade, metodo)
        if calc:
            _, valor_float, _ = calc
    await mover_para_entrega(ctx.channel)
    await enviar_para_vendas(membro, quantidade, metodo, valor_float)
    await ctx.send("Ticket aprovado e postado em vendas!", delete_after=5)

@bot.command(name="pagamento")
async def cmd_pagamento(ctx):
    await cmd_pago(ctx)

@bot.command(name="pagar")
async def cmd_pagar(ctx, membro: discord.Member = None):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("aprovado-") and not ctx.channel.name.startswith("entrega-"):
        await ctx.send("Use só dentro de um ticket aprovado!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        dados_tmp = info_ticket.get(ctx.channel.id, {})
        membro = dados_tmp.get("cliente_obj")
        if membro is None:
            await ctx.send("Marca a pessoa! `!pagar @pessoa`", delete_after=10)
            return
    dados_tmp = info_ticket.get(ctx.channel.id, {})
    qtd_tmp = dados_tmp.get("quantidade", "")
    metodo_tmp = dados_tmp.get("metodo", "")
    val_tmp = dados_tmp.get("valor", "")
    embed_pv = discord.Embed(title="Pedido entregue com sucesso!", description=f"Obrigado pela compra e pela confiança na SD MARKET!\n\nSe precisar de suporte, nossa equipe está à disposição.\n**Conte como foi sua experiência: deixe sua avaliação no canal abaixo.**\n\n➤ **Produto:** {qtd_tmp} Robux via {metodo_tmp}\n➤ **Valor:** R$ {val_tmp}", color=PRETO)
    await enviar_pv(membro, embed_pv)
    embed = discord.Embed(title="ROBUX PAGO | SD MARKET", description=f"✦ {membro.mention} seus Robux foram pagos!\n\n➤ **Produto:** {qtd_tmp} Robux via {metodo_tmp}\n➤ **Valor:** R$ {val_tmp}\n\nConfira no seu Roblox!\n\nObrigado por comprar na SD MARKET!\n\nSe puder, deixe sua avaliação em <#{ID_AVALIACAO}>", color=PRETO)
    await ctx.send(embed=embed)
    cargo = ctx.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
    if cargo:
        try:
            await membro.add_roles(cargo, reason="Aguardando avaliação - SD MARKET")
        except:
            pass

@bot.command(name="robuxpago")
async def cmd_robuxpago(ctx, membro: discord.Member = None):
    await cmd_pagar(ctx, membro)

@bot.command(name="entregue")
async def cmd_entregue(ctx, membro: discord.Member = None):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("entrega-") and not ctx.channel.name.startswith("aprovado-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        dados_tmp = info_ticket.get(ctx.channel.id, {})
        membro = dados_tmp.get("cliente_obj")
        if membro is None:
            await ctx.send("Marca a pessoa! `!entregue @pessoa`", delete_after=10)
            return
    dados_tmp = info_ticket.get(ctx.channel.id, {})
    qtd_tmp = dados_tmp.get("quantidade", "")
    val_tmp = dados_tmp.get("valor", "")
    embed = discord.Embed(title="PEDIDO ENTREGUE | SD MARKET", description=f"✦ {membro.mention} seu pedido foi concluído!\n\n➤ **Produto entregue:** {qtd_tmp}\n➤ **Valor pago:** R$ {val_tmp}\n\n──── ✦\nObrigado por comprar na SD MARKET!\n\nSe puder, deixe sua avaliação em <#{ID_AVALIACAO}>\n\nSD MARKET", color=PRETO)
    embed.set_thumbnail(url=membro.display_avatar.url)
    await ctx.send(embed=embed)
    cargo = ctx.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
    if cargo:
        try:
            await membro.add_roles(cargo)
        except:
            pass

# ================= !aprovado - VENDAS + PV OBRIGADO PELA COMPRA =================
@bot.command(name="aprovado")
async def cmd_aprovado(ctx, *args):
    try:
        await ctx.message.delete()
    except:
        pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    dados = info_ticket.get(ctx.channel.id, {})
    membro = ctx.message.mentions[0] if ctx.message.mentions else dados.get("cliente_obj", ctx.author)
    resto = [a for a in args if not a.startswith("<@")]
    if len(resto) >= 2:
        valor = resto[-1]
        metodo = resto[-2]
        quantidade = " ".join(resto[:-2]) if len(resto) > 2 else dados.get("quantidade", "Robux")
    else:
        quantidade = dados.get("quantidade", "Robux")
        metodo = dados.get("metodo", "PLUS")
        valor = dados.get("valor_float", dados.get("valor", None))
    valor_float = None
    try:
        if valor is not None and str(valor).lower() != "a confirmar":
            valor_float = float(str(valor).replace("R$", "").replace(" ", "").replace(",", "."))
        if not valor_float or valor_float == 0:
            raise ValueError
    except:
        calc = calcular_valor_base(quantidade, metodo)
        if calc:
            qtd_num, valor_float, nome_metodo = calc
        else:
            nums = re.findall(r"\d+", str(quantidade))
            if nums:
                q = int(nums[0])
                valor_float = round(q * 0.048, 2) if "plus" in str(metodo).lower() else round(q * 0.046, 2)
            else:
                valor_float = 0.0
    # 1. Manda no canal de vendas com data/hora certa
    await enviar_para_vendas(membro, quantidade, metodo, valor_float)
    # 2. Manda PV "Obrigado pela compra"
    valor_txt = f"R$ {valor_float:.2f}".replace(".", ",")
    embed_pv = discord.Embed(title="Obrigado pela compra!", description=f"✦ Olá, **{membro.display_name}**!\n\nObrigado pela compra e pela confiança na SD MARKET!\n\n➤ **Produto:** {quantidade} Robux via {metodo}\n➤ **Valor pago:** {valor_txt}\n\nSe precisar de suporte, nossa equipe está à disposição.\n**Conte como foi sua experiência: deixe sua avaliação no canal abaixo.**\n\nSD MARKET", color=PRETO)
    await enviar_pv(membro, embed_pv)
    await ctx.send(f"Postado em <#{CANAL_VENDAS}> e PV enviado pra {membro.mention}!", delete_after=10)

@bot.command(name="venda")
async def cmd_venda(ctx, *args):
    await cmd_aprovado(ctx, *args)

# ================= !fechar =================
@bot.command(name="fechar")
async def cmd_fechar(ctx):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("entrega-") and not ctx.channel.name.startswith("aprovado-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    await ctx.send("Ticket será fechado em 5 segundos...")
    await asyncio.sleep(5)
    try:
        await ctx.channel.delete()
    except:
        pass

@bot.command(name="close")
async def cmd_close(ctx):
    await cmd_fechar(ctx)

@bot.command(name="trancar")
async def cmd_trancar(ctx):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Só ADM!", delete_after=5)
        return
    await ctx.send("Trancando TUDO... Aguarde!")
    guild = ctx.guild
    cargo_membro = discord.utils.get(guild.roles, name="Membro")
    if not cargo_membro:
        cargo_membro = await guild.create_role(name="Membro")
    canais_livres = [ID_REGRAS, ID_ENTRADA, ID_TERMOS, ID_SORTEIO]
    for categoria in guild.categories:
        if categoria.id in [ID_CATEGORIA_TICKET, ID_CATEGORIA_ENTREGA]:
            continue
        try:
            await categoria.set_permissions(guild.default_role, read_messages=False)
            await categoria.set_permissions(cargo_membro, read_messages=True)
        except:
            pass
    for canal in guild.channels:
        if canal.id in [ID_CATEGORIA_TICKET, ID_CATEGORIA_ENTREGA]:
            continue
        if canal.id in canais_livres:
            try:
                await canal.set_permissions(guild.default_role, read_messages=True, send_messages=False)
                await canal.set_permissions(cargo_membro, read_messages=True, send_messages=False)
            except:
                pass
            continue
        try:
            if isinstance(canal, discord.TextChannel):
                await canal.edit(sync_permissions=False)
            await canal.set_permissions(guild.default_role, read_messages=False)
            await canal.set_permissions(cargo_membro, read_messages=True, send_messages=True)
        except:
            pass
    await ctx.send("Pronto!")

@bot.event
async def on_command_error(ctx, error):
    print(f"ERRO NO COMANDO {ctx.command}: {error}")

@bot.command(name="teste")
async def cmd_teste(ctx):
    await ctx.send(f"Bot tá funcionando! Oi {ctx.author.mention}")

@bot.command(name="call")
async def cmd_call(ctx):
    if ctx.author.id != ID_DONO:
        await ctx.send("Só o dono pode usar!", delete_after=5)
        return
    canal = bot.get_channel(ID_CALL_FIXA)
    if not canal:
        await ctx.send(f"Não achei a call {ID_CALL_FIXA}!", delete_after=10)
        return
    try:
        vc = ctx.guild.voice_client
        if vc is None:
            await canal.connect()
        else:
            await vc.move_to(canal)
        await ctx.send("Entrei na call!", delete_after=10)
    except Exception as e:
        await ctx.send(f"Erro pra entrar: `{e}`", delete_after=15)
        print(f"ERRO CALL: {e}")

@bot.command()
async def setup(ctx):
    if ctx.author.id != ID_DONO:
        await ctx.send("Só o dono pode usar o !setup!", delete_after=5)
        try:
            await ctx.message.delete()
        except:
            pass
        return
    try:
        await ctx.message.delete()
    except:
        pass
    canal_entrada = bot.get_channel(ID_ENTRADA)
    if canal_entrada:
        async for m in canal_entrada.history(limit=20):
            try:
                await m.delete()
            except:
                pass
        e_entrada = discord.Embed(title="SEJA BEM-VINDO(A) À SD MARKET!", description="É um prazer receber você em nossa comunidade! Somos uma loja especializada na venda de **Robux**, sempre buscando oferecer qualidade, segurança e um atendimento de excelência.\n\nAgradecemos por escolher fazer parte da nossa comunidade. Esperamos que se sinta à vontade, aproveite sua experiência e tenha ótimos momentos conosco.\n\n**SD MARKET — Sua confiança é a nossa prioridade.**\n\nSeja muito bem-vindo(a)! É um prazer ter você conosco!", color=PRETO)
        e_entrada.set_image(url=LINK_BANNER_ENTRADA)
        await canal_entrada.send(embed=e_entrada)
    canal_regras = bot.get_channel(ID_REGRAS)
    if canal_regras:
        async for m in canal_regras.history(limit=50):
            try:
                await m.delete()
            except:
                pass
        e1 = discord.Embed(title="REGRAS OFICIAIS | SD MARKET", description="Seja muito bem-vindo(a) à **SD MARKET**!\n\nPara garantir um ambiente seguro, respeitoso e organizado, estabelecemos algumas diretrizes que devem ser respeitadas por todos os membros. A permanência em nosso servidor representa a concordância com as regras descritas abaixo.\n\n────── ✦ ──────\n\n**01. Respeito e Convivência**\n\nTodos os membros devem manter uma postura respeitosa e cordial dentro do servidor. Não serão tolerados comportamentos ofensivos, discriminação, racismo, homofobia, xenofobia, ameaças, provocações ou qualquer manifestação de preconceito e discurso de ódio.\n\n**02. Privacidade e Segurança**\n\nA privacidade de todos deve ser respeitada. É expressamente proibido divulgar, compartilhar ou expor informações pessoais de terceiros sem autorização. Qualquer tentativa de vazamento de dados, exposição ou violação de privacidade poderá resultar em banimento imediato.\n\n**03. Conteúdo Impróprio**\n\nNão será permitido o envio ou compartilhamento de conteúdos sexuais, explícitos, violentos ou inadequados. Essa restrição se aplica a mensagens, imagens, vídeos, nomes de usuário, apelidos e fotos de perfil, independentemente do canal utilizado.\n\n**04. Organização dos Canais**\n\nCada canal possui uma finalidade específica e deve ser utilizado corretamente. Não serão permitidos spam, flood, mensagens repetitivas ou qualquer comportamento que prejudique a organização do servidor. Dúvidas, solicitações e assuntos relacionados às compras devem ser direcionados aos canais apropriados.\n\n**05. Divulgação e Publicidade**\n\nÉ proibida a divulgação de lojas, servidores, comunidades, produtos ou serviços externos sem autorização prévia da administração. O compartilhamento de convites, propagandas ou mensagens promocionais não autorizadas poderá resultar na remoção do conteúdo e na aplicação de penalidades.\n\n**06. Compras e Responsabilidades**\n\nTodas as compras realizadas na SD MARKET estão sujeitas aos Termos de Compra estabelecidos pela loja. É responsabilidade do cliente ler e compreender as condições antes de realizar qualquer pagamento. Para evitar problemas, todas as negociações devem ocorrer pelos canais oficiais da loja. Em caso de dúvidas, atrasos ou dificuldades relacionadas a um pedido, o cliente deverá entrar em contato com a equipe por meio do suporte oficial.\n\n**07. Conduta com a Equipe**\n\nTodos os membros devem respeitar os administradores, moderadores e demais integrantes da equipe. Orientações da administração devem ser seguidas, e qualquer problema deverá ser comunicado de maneira educada e pelos canais adequados. É proibido se passar por integrantes da equipe ou utilizar indevidamente seus nomes e cargos.\n\n**08. Diretrizes do Discord**\n\nTodos os participantes devem cumprir os Termos de Serviço e as Diretrizes da Comunidade do Discord. A idade mínima exigida para utilizar a plataforma no Brasil é de 13 anos, respeitadas as demais exigências aplicáveis.\n\n**09. Penalidades e Medidas Disciplinares**\n\nO descumprimento de qualquer regra poderá resultar em advertência, silenciamento temporário (mute), expulsão do servidor (kick) ou banimento. A penalidade será determinada pela administração de acordo com a gravidade da infração, podendo casos mais sérios resultar em banimento imediato, sem necessidade de aviso prévio.\n\n────── ✦ ──────\n\n**CONSIDERAÇÕES FINAIS**\n\nA administração da SD MARKET reserva-se o direito de analisar situações não previstas nestas regras e aplicar as medidas necessárias para preservar a segurança, a organização e o bom funcionamento da comunidade.\n\nAs regras poderão ser atualizadas a qualquer momento, sendo responsabilidade de cada membro acompanhar possíveis alterações.\n\n**SD MARKET**\n*Sua confiança, nossa prioridade.*", color=PRETO)
        await canal_regras.send(LINK_FOTO_REGRAS)
        await canal_regras.send(embed=e1, view=ViewRegras())
    canal_termos = bot.get_channel(ID_TERMOS)
    if canal_termos:
        async for m in canal_termos.history(limit=20):
            try:
                await m.delete()
            except:
                pass
        e_termos = discord.Embed(title="TERMOS E RESPONSABILIDADES | SD MARKET", description="✦ Ao realizar uma compra, o cliente declara estar de acordo com os seguintes termos e condições:\n\n**1. Pagamento:** A entrega será iniciada somente após a confirmação do pagamento.\n\n**2. Reembolso:** O reembolso será realizado somente em caso de não entrega por responsabilidade da loja, em até 48 horas.\n\n**3. Prazo de Entrega:** O prazo máximo para entrega é de até 72 horas após a confirmação do pagamento.\n\n**4. Responsabilidades:** A loja compromete-se a realizar a entrega dentro do prazo e oferecer suporte ao cliente. O cliente deve conferir seu pedido antes do pagamento e fornecer informações corretas.\n\n**5. Cancelamento:** O cancelamento será permitido somente antes do início do processo de entrega. Após a entrega, não haverá reembolso por arrependimento, e o produto ficará sob responsabilidade do cliente.\n\n**6. Dados do Cliente:** É responsabilidade do comprador conferir seu nick e todas as informações fornecidas antes de finalizar a compra.\n\n**7. Atendimento e Tickets:** Tickets sem resposta por mais de 48 horas poderão ser encerrados pela equipe da loja.\n\n**8. Robux Pendente:** Compras realizadas por Gamepass podem apresentar um período de pendência de 3 a 7 dias, conforme os prazos e regras da Roblox.\n\n**9. Segurança e Condições Gerais:** Menores de idade devem possuir autorização dos responsáveis. Fraudes ou chargebacks poderão resultar em banimento. A SD MARKET é uma loja independente, sem vínculo oficial com a Roblox Corporation.\n\n──── ✦\n\n**SD MARKET — Transparência, segurança e compromisso em cada negociação.**", color=PRETO)
        await canal_termos.send(embed=e_termos)
    canal_painel = bot.get_channel(ID_PAINEL_TICKET)
    if canal_painel:
        async for m in canal_painel.history(limit=20):
            try:
                await m.delete()
            except:
                pass
        await canal_painel.send(embed=embed_painel_ticket(), view=ViewPainelTicketNovo())
    canal_calc = bot.get_channel(ID_CALC)
    if canal_calc:
        async for m in canal_calc.history(limit=20):
            try:
                await m.delete()
            except:
                pass
        e1 = discord.Embed(title="CALCULADORA | SD MARKET", description="✦ Olá! Bem-vindo(a) à calculadora da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Consulte os valores e simule a sua compra de forma rápida e segura.\n➤ Escolha uma das opções abaixo para iniciar a simulação.\n\n**Robux por Game Pass**\n➤ Roblox fica com 30% - você recebe 70%\n\n**Robux via Plus**\n➤ Sem taxa - você recebe 100%\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        e1.set_image(url=LINK_BANNER_CALC)
        await canal_calc.send(embed=e1, view=ViewCalcUnificada())
    canal_av = bot.get_channel(ID_AVALIACAO)
    if canal_av:
        async for m in canal_av.history(limit=20):
            try:
                if m.author == bot.user:
                    await m.delete()
            except:
                pass

async def manter_na_call():
    await bot.wait_until_ready()
    while True:
        try:
            canal = bot.get_channel(ID_CALL_FIXA)
            if canal is not None:
                guild = canal.guild
                vc = guild.voice_client
                if vc is None:
                    await canal.connect()
                    print(f"Entrei na call fixa: {canal.name}")
                elif vc.channel.id != ID_CALL_FIXA:
                    await vc.move_to(canal)
                    print(f"Voltei pra call fixa: {canal.name}")
        except Exception as e:
            print(f"Erro ao entrar na call: {e}")
        await asyncio.sleep(10)

@bot.event
async def on_voice_state_update(member, before, after):
    if member.id == bot.user.id:
        if after.channel is None:
            print("Bot foi tirado da call, vou voltar...")
            await asyncio.sleep(2)
            canal = bot.get_channel(ID_CALL_FIXA)
            if canal:
                try:
                    if member.guild.voice_client is None:
                        await canal.connect()
                except:
                    pass

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(ViewRegras())
    bot.add_view(ViewPainelTicketNovo())
    bot.add_view(ViewControleTicket())
    bot.add_view(ViewCalcUnificada())
    bot.add_view(ViewSorteio())
    bot.add_view(ViewPainelSorteio())
    bot.add_view(ViewPixCopiaCola("teste", CHAVE_PIX_PADRAO))
    bot.loop.create_task(manter_na_call())

bot.run(TOKEN)
