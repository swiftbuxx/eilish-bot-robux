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
ID_COMPRE = 1583300100229435525
ID_CALC = 1577757952398331985
ID_ATENDIMENTO = 1577758128626208869
ID_ATENDENTE = 1577743073264279675
ID_CATEGORIA_PAGAMENTO = 1577759156516167690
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

TABELA_GAMEPASS_COM_TAXA = {100: 4.60, 200: 9.20, 300: 13.80, 400: 18.40, 500: 23.00, 600: 27.60, 700: 32.20, 800: 36.80, 900: 41.40, 1000: 46.00}
TABELA_GAMEPASS_SEM_TAXA = {100: 3.70, 200: 7.40, 300: 11.10, 400: 14.80, 500: 18.50, 600: 22.20, 700: 25.90, 800: 29.60, 900: 33.30, 1000: 37.00}
TABELA_PLUS = {100: 4.80, 200: 9.60, 300: 14.40, 400: 19.20, 500: 24.00, 600: 28.80, 700: 33.60, 800: 38.40, 900: 43.20, 1000: 48.00}

info_ticket = {}
mensagens_pendentes = {}
sorteios_ativos = {}
atendimento_assumido = {}

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_channels

def validar_qtd(valor_str):
    try:
        q = int(valor_str)
    except:
        return None
    if q < 100 or q % 100 != 0:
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

async def enviar_para_entrega(nick, qtd_robux, valor_pago, usou_desconto, via, link_print, cliente_mention="", cliente_obj=None, ticket_id=None, ticket_mention=""):
    canal = bot.get_channel(ID_ATENDIMENTO)
    if not canal:
        return
    via_upper = (via or "").upper().strip()
    if "GAME" in via_upper or via_upper == "PASS":
        via_texto = "Via Game Pass"
    elif "PLUS" in via_upper:
        via_texto = "Via Plus"
    else:
        via_texto = f"{via}"
    embed = discord.Embed(
        title="⏳ Pedido pendente",
        description=f"⏳ **Pedido pendente no ticket {ticket_mention} - a pagar**\n\n**Cliente:** {nick} {cliente_mention}\n**Pedido:** {qtd_robux} Robux {via_texto}\n**Valor:** R$ {valor_pago}",
        color=PRETO
    )
    if cliente_obj is not None:
        try:
            embed.set_thumbnail(url=cliente_obj.display_avatar.url)
        except:
            pass
    msg = await canal.send(embed=embed)
    if ticket_id:
        mensagens_pendentes[ticket_id] = msg.id

class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux? (100, 200, 300...)", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        q = validar_qtd(self.qtd.value)
        if q is None:
            await interaction.response.send_message("Digita só número! Ex: 100", ephemeral=True)
            return
        if q == -1:
            await interaction.response.send_message("❌ Só pode calcular **acima de 100 Robux e de 100 em 100**!", ephemeral=True)
            return
        gamepass_criar = math.ceil(q / 0.70)
        taxa_robux = gamepass_criar - q
        com_taxa = TABELA_GAMEPASS_COM_TAXA.get(q, round(q * 0.046, 2))
        sem_taxa = TABELA_GAMEPASS_SEM_TAXA.get(q, round(q * 0.037, 2))
        com_txt = f"{com_taxa:.2f}".replace(".", ",")
        sem_txt = f"{sem_taxa:.2f}".replace(".", ",")
        embed = discord.Embed(title="CALCULADORA | SD MARKET", description=f"✦ Simulação de compra realizada!\n\n**🎮 GAME PASS**\n\n➤ **Robux que você quer receber:** {q} Robux\n➤ **Game Pass que precisa criar:** {gamepass_criar} Robux\n➤ **Taxa do Roblox (30%):** -{taxa_robux} Robux\n➤ **Você recebe:** {q} Robux (70%)\n\n**💰 COM TAXA:** **R$ {com_txt}**\n**💰 SEM TAXA:** **R$ {sem_txt}**\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed.set_footer(text="SD MARKET • Game Pass • Você recebe 70%")
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        await interaction.response.send_message(embed=embed, ephemeral=True)

class ModalPlus(discord.ui.Modal, title="Robux via Plus"):
    qtd = discord.ui.TextInput(label="Quantos Robux? (100, 200, 300...)", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        q = validar_qtd(self.qtd.value)
        if q is None:
            await interaction.response.send_message("Digita só número! Ex: 100", ephemeral=True)
            return
        if q == -1:
            await interaction.response.send_message("❌ Só pode calcular **acima de 100 Robux e de 100 em 100**!", ephemeral=True)
            return
        valor = TABELA_PLUS.get(q, round(q * 0.048, 2))
        valor_txt = f"{valor:.2f}".replace(".", ",")
        embed = discord.Embed(title="CALCULADORA | SD MARKET", description=f"✦ Simulação de compra realizada!\n\n**⚡ VIA PLUS**\n\n➤ **Robux que você quer receber:** {q} Robux\n➤ **Taxa do Roblox:** 0 Robux\n➤ **Você recebe:** {q} Robux (100%)\n\n**💰 VALOR:** **R$ {valor_txt}**\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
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
        await interaction.response.send_message("✅ Regras aceitas! Acesso liberado!", ephemeral=True)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.channel.id == ID_AVALIACAO:
        cargo = message.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
        if cargo and cargo in message.author.roles:
            try:
                await message.author.remove_roles(cargo)
            except:
                pass
        try:
            emoji_robux = bot.get_emoji(ID_EMOJI_ROBUX)
            if emoji_robux:
                await message.add_reaction(emoji_robux)
            else:
                await message.add_reaction(EMOJI_ROBUX)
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
        if channel.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA]:
            return
        try:
            await channel.set_permissions(guild.default_role, read_messages=False)
            await channel.set_permissions(cargo_membro, read_messages=True)
        except:
            pass
        return
    if channel.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA, ID_REGRAS, ID_ENTRADA, ID_TERMOS, ID_SORTEIO, ID_PAINEL_SORTEIO]:
        return
    if channel.name.startswith("ticket-") or channel.name.startswith("entrega-"):
        return
    try:
        await channel.edit(sync_permissions=False)
        await channel.set_permissions(guild.default_role, read_messages=False)
        await channel.set_permissions(cargo_membro, read_messages=True, send_messages=True)
    except:
        pass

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

async def mover_para_entrega(channel):
    dados = info_ticket.get(channel.id, {})
    if channel.id in info_ticket:
        info_ticket[channel.id]["status"] = "COMPROU"
        info_ticket[channel.id]["status_texto"] = "Cliente comprou"
    qtd_txt = dados.get("quantidade", "Não informado")
    metodo_txt = dados.get("metodo", "Não informado")
    valor_txt = dados.get("valor", "A confirmar")
    cliente_obj = dados.get("cliente_obj", None)
    try:
        numeros = re.findall(r"\d+", str(qtd_txt))
        qtd_num = numeros[0] if numeros else "0"
        metodo_limpo = "via-plus" if "PLUS" in str(metodo_txt).upper() else "via-gamepass"
        novo_nome = f"entrega-{qtd_num}-robux-{metodo_limpo}"
        await channel.edit(name=novo_nome)
    except:
        pass
    categoria_entrega = bot.get_channel(ID_CATEGORIA_ENTREGA)
    if categoria_entrega:
        try:
            await channel.edit(category=categoria_entrega)
        except:
            pass
    try:
        await channel.purge(limit=100)
    except:
        pass
    embed = discord.Embed(
        title="PAGAMENTO CONFIRMADO | SD MARKET",
        description=f"✦ Seu pagamento foi confirmado com sucesso!\n\n**ROBUX:** {qtd_txt}\n**MÉTODO:** {metodo_txt}\n**VALOR PAGO:** R$ {valor_txt}\n**DATA:** {agora_br()}\n\n➤ Aguarde enquanto um moderador realiza a entrega dos seus Robux.\n➤ Seu pedido já está sendo processado pela nossa equipe.\n➤ Assim que a entrega for concluída, avisaremos neste mesmo ticket e no seu PV.\n➤ Fique de olho no seu PV e neste canal, por favor aguarde.\n\n──── ✦",
        color=PRETO
    )
    embed.set_footer(text="SD MARKET • Pagamento Confirmado • Aguarde a entrega")
    if cliente_obj is not None:
        try:
            embed.set_thumbnail(url=cliente_obj.display_avatar.url)
        except:
            pass
    await channel.send(embed=embed)
    embed_pv = discord.Embed(
        title="PAGAMENTO CONFIRMADO | SD MARKET",
        description=f"✦ Olá, **{cliente_obj.display_name if cliente_obj else ''}**!\n\nSeu pagamento foi confirmado com sucesso!\n\n**ROBUX:** {qtd_txt}\n**MÉTODO:** {metodo_txt}\n**VALOR PAGO:** R$ {valor_txt}\n**DATA:** {agora_br()}\n\n➤ Por favor aguarde, sua entrega já está sendo processada.\n➤ Assim que a entrega for concluída, avisaremos aqui no seu PV e no ticket.\n➤ Não precisa mandar mensagem, é só aguardar.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.",
        color=PRETO
    )
    await enviar_pv(cliente_obj, embed_pv)
    canal_atend = bot.get_channel(ID_ATENDIMENTO)
    msg_id = mensagens_pendentes.get(channel.id)
    if canal_atend and msg_id:
        try:
            msg = await canal_atend.fetch_message(msg_id)
            embed_pago = discord.Embed(
                title="✅ Pedido pago",
                description=f"✅ **Pedido no ticket {channel.mention} - PAGO**\n\n**Cliente:** {dados.get('nick','')} {dados.get('cliente_mention','')}\n**Pedido:** {qtd_txt} Robux {metodo_txt}\n**Valor pago:** R$ {valor_txt}\n**Data:** {agora_br()}",
                color=0x00FF00
            )
            await msg.edit(embed=embed_pago)
        except:
            pass
    if dados:
        await enviar_para_entrega(
            nick=dados.get("nick", "Não informado"),
            qtd_robux=dados.get("quantidade", "Não informado"),
            valor_pago=dados.get("valor", "A confirmar"),
            usou_desconto=dados.get("desconto", False),
            via=dados.get("metodo", "Não informado"),
            link_print=dados.get("print_link", "Sem print"),
            cliente_mention=dados.get("cliente_mention", ""),
            cliente_obj=dados.get("cliente_obj", None),
            ticket_id=channel.id,
            ticket_mention=channel.mention
        )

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

class ViewPixCopiaCola(discord.ui.View):
    def __init__(self, copia_cola, chave_pix):
        super().__init__(timeout=None)
        self.copia_cola = copia_cola
        self.chave_pix = chave_pix
    @discord.ui.button(label="Copiar Chave PIX", style=discord.ButtonStyle.secondary, emoji=EMOJI_PIX, custom_id="btn_copiar_pix_chave")
    async def copiar_chave(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"{self.chave_pix}", ephemeral=True)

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
            await ctx.send("Usa assim: `!pix @pessoa 23.00` ou `!desconto 5` antes e depois `!pix @pessoa`", delete_after=10)
            return
    else:
        try:
            valor_float = float(valor.replace("R$", "").replace(" ", "").replace(",", "."))
        except:
            await ctx.send("Valor inválido! Ex: `!pix @pessoa 23.00`", delete_after=10)
            return
    valor_txt = f"R$ {valor_float:.2f}".replace(".", ",")
    if ctx.channel.id in info_ticket:
        info_ticket[ctx.channel.id]["valor"] = valor_txt
        info_ticket[ctx.channel.id]["valor_float"] = valor_float
    copia_cola = gerar_pix_copia_cola(chave_pix, "MARCOS VINICIOS", "SAO PAULO", valor_float)
    embed = discord.Embed(
        title="PAGAMENTO VIA PIX | SD MARKET",
        description=f"Olá, **{membro.mention}**! Para concluir seu pedido, realize o pagamento pelos dados abaixo:\n\n**Nome:** Marcos Vinicios\n**Banco:** Mercado Pago\n**Chave PIX:** `{chave_pix}`\n\n**💰 VALOR A PAGAR:**\n# {valor_txt}\n\n**Após o pagamento, envie o comprovante neste ticket e aguarde a confirmação de um atendente.**\n\n✦ **SD MARKET — Sua confiança, nossa prioridade.**",
        color=PRETO
    )
    embed.set_thumbnail(url=membro.display_avatar.url)
    embed.set_footer(text="SD MARKET • Clique em Copiar Chave PIX")
    await ctx.send(embed=embed, view=ViewPixCopiaCola(copia_cola, chave_pix))
    embed_pv = discord.Embed(
        title="PAGAMENTO VIA PIX | SD MARKET",
        description=f"Olá, **{membro.display_name}**! Para concluir seu pedido, realize o pagamento:\n\n**Nome:** Marcos Vinicios\n**Banco:** Mercado Pago\n**Chave PIX:** `{chave_pix}`\n\n**💰 VALOR A PAGAR:**\n# {valor_txt}\n\n**Após o pagamento, envie o comprovante no ticket e aguarde a confirmação.**\n\n✦ **SD MARKET — Sua confiança, nossa prioridade.**",
        color=PRETO
    )
    await enviar_pv(membro, embed_pv)

@bot.command(name="desconto")
async def cmd_desconto(ctx, porc: str = None):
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
    if porc is None:
        await ctx.send("Usa assim: `!desconto 5` -> desconto de 5%", delete_after=10)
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
        await ctx.send("Não consegui ler a quantidade! Ex: 1000 Robux", delete_after=10)
        return
    qtd, valor_base, nome_metodo = resultado
    desconto_valor = valor_base * (porc_float / 100)
    valor_final = valor_base - desconto_valor
    dados["valor"] = f"{valor_final:.2f}".replace(".", ",")
    dados["valor_float"] = valor_final
    dados["desconto"] = True
    dados["desconto_porc"] = porc_float
    dados["valor_base"] = valor_base
    info_ticket[ctx.channel.id] = dados
    valor_base_txt = f"{valor_base:.2f}".replace(".", ",")
    desconto_txt = f"{desconto_valor:.2f}".replace(".", ",")
    valor_final_txt = f"{valor_final:.2f}".replace(".", ",")
    embed = discord.Embed(
        title="DESCONTO APLICADO | SD MARKET",
        description=f"✦ Desconto aplicado com sucesso!\n\n**Pedido:** {qtd} Robux via {nome_metodo}\n**Valor normal:** R$ {valor_base_txt}\n**Desconto:** {porc_float:.0f}% (- R$ {desconto_txt})\n\n**💰 VALOR FINAL:**\n# R$ {valor_final_txt}\n\n➤ Agora é só usar `!pix` que já vai com esse valor!\n\n──── ✦\nSD MARKET",
        color=PRETO
    )
    await ctx.send(embed=embed)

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
                if "plus" in str(metodo).lower():
                    valor_float = round(q * 0.048, 2)
                else:
                    valor_float = round(q * 0.046, 2)
            else:
                valor_float = 0.0
    valor_txt = f"R$ {valor_float:.2f}".replace(".", ",")
    canal_vendas = bot.get_channel(CANAL_VENDAS)
    if canal_vendas is None:
        await ctx.send("Não achei o canal de vendas!", delete_after=10)
        return
    pedido_id = str(uuid.uuid4())
    payment_id = str(random.randint(1900000000000, 1999999999999))
    data_certa = agora_br()
    embed = discord.Embed(
        title="Compra aprovada com sucesso",
        description=f"**Produtos adquiridos**\n`1x - {quantidade} - {str(metodo).upper()}`\n\n**Valor pago**\n{valor_txt}\n\n**Avaliação**\nNenhuma avaliação\n\nPedido: {pedido_id} | Payment: {payment_id} | {data_certa}",
        color=PRETO
    )
    embed.set_author(name=membro.display_name, icon_url=membro.display_avatar.url)
    embed.set_thumbnail(url=membro.display_avatar.url)
    await canal_vendas.send(content=f"{membro.mention}", embed=embed)
    await ctx.send(f"Postado em <#{CANAL_VENDAS}> marcando {membro.mention}! ✅", delete_after=10)

@bot.command(name="venda")
async def cmd_venda(ctx, *args):
    await cmd_aprovado(ctx, *args)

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
    await mover_para_entrega(ctx.channel)

@bot.command(name="pagamento")
async def cmd_pagamento(ctx):
    await cmd_pago(ctx)

@bot.command(name="entregue")
async def cmd_entregue(ctx, membro: discord.Member = None, quantidade: str = None, valor: str = None, pedido_id: str = None):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("entrega-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        dados_tmp = info_ticket.get(ctx.channel.id, {})
        membro = dados_tmp.get("cliente_obj")
        if membro is None:
            await ctx.send("Marca a pessoa! Usa assim: `!entregue @pessoa`", delete_after=10)
            return
    if ctx.channel.id in info_ticket:
        info_ticket[ctx.channel.id]["status"] = "COMPROU"
        info_ticket[ctx.channel.id]["status_texto"] = "Cliente comprou"
    if pedido_id is None:
        pedido_id = str(ctx.channel.id)[-4:]
    dados_tmp = info_ticket.get(ctx.channel.id, {})
    qtd_tmp = dados_tmp.get("quantidade", quantidade or "")
    val_tmp = dados_tmp.get("valor", valor or "")
    if quantidade and valor:
        detalhe_pv = f"Seu pedido de **{quantidade} Robux** foi entregue com sucesso.\n\n**Valor:** R$ {valor}\n**Pedido:** #{pedido_id}"
        detalhe_ticket = f"**Produto entregue:** {quantidade} Robux\n**Valor pago:** R$ {valor}\n**Número do pedido:** #{pedido_id}"
    else:
        detalhe_pv = f"Seu pedido de **{qtd_tmp}** foi entregue com sucesso.\n\n**Valor pago:** R$ {val_tmp}\n**Pedido:** #{pedido_id}"
        detalhe_ticket = f"**Produto entregue:** {qtd_tmp}\n**Valor pago:** R$ {val_tmp}\n**Número do pedido:** #{pedido_id}"
    embed_pv = discord.Embed(
        title="PEDIDO ENTREGUE | SD MARKET",
        description=f"✦ Olá, **{membro.name}**,\n\n➤ {detalhe_pv}\n\n──── ✦\nAgradecemos pela preferência e pela confiança.\n\nSe possível, deixe sua avaliação em <#{ID_AVALIACAO}>. Sua opinião é muito importante para nós.\n\nSD MARKET\nSua confiança, nossa prioridade.",
        color=PRETO
    )
    embed_pv.set_image(url=LINK_PRINT_ENTREGA)
    await enviar_pv(membro, embed_pv)
    embed = discord.Embed(title="PEDIDO ENTREGUE | SD MARKET", description=f"✦ {membro.mention} seu pedido foi concluído!\n\n➤ {detalhe_ticket}\n\n──── ✦\nObrigado por comprar na SD MARKET!\n\nSe puder, deixe sua avaliação em <#{ID_AVALIACAO}>\n\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    embed.set_thumbnail(url=membro.display_avatar.url)
    embed.set_footer(text="SD MARKET • Deixe sua avaliação!")
    await ctx.send(embed=embed)
    cargo = ctx.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
    if cargo:
        try:
            await membro.add_roles(cargo)
        except:
            pass

@bot.command(name="entregar")
async def cmd_entregar(ctx, membro: discord.Member = None, quantidade: str = None, valor: str = None, pedido_id: str = None):
    await cmd_entregue(ctx, membro, quantidade, valor, pedido_id)

@bot.command(name="entreguei")
async def cmd_entreguei(ctx, membro: discord.Member = None, quantidade: str = None, valor: str = None, pedido_id: str = None):
    await cmd_entregue(ctx, membro, quantidade, valor, pedido_id)

@bot.command(name="fechar")
async def cmd_fechar(ctx, *, motivo: str = None):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("entrega-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    dados = info_ticket.get(ctx.channel.id, {})
    categoria = ctx.channel.category.name.lower() if ctx.channel.category else ""
    if motivo is None:
        if dados.get("status") == "COMPROU" or "entrega" in categoria:
            status = "COMPROU"
        else:
            status = "ABRIU E FECHOU"
    else:
        motivo_low = motivo.lower()
        if "compr" in motivo_low and "nao" not in motivo_low and "não" not in motivo_low:
            status = "COMPROU"
        elif "nao" in motivo_low or "não" in motivo_low:
            status = "NÃO COMPROU"
        else:
            status = "ABRIU E FECHOU"
    await ctx.send(f"Ticket será fechado em 5 segundos... Status: **{status}**")
    await asyncio.sleep(5)
    try:
        await ctx.channel.delete()
    except:
        pass

@bot.command(name="close")
async def cmd_close(ctx, *, motivo: str = None):
    await cmd_fechar(ctx, motivo=motivo)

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
        if categoria.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA]:
            continue
        try:
            await categoria.set_permissions(guild.default_role, read_messages=False)
            await categoria.set_permissions(cargo_membro, read_messages=True)
        except:
            pass
    for canal in guild.channels:
        if canal.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA]:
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
    await ctx.send("Pronto! Agora quem não aceitou as regras só vê #regras e #entrada!")

class ViewAtendimento(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Assumir Atendimento", style=discord.ButtonStyle.secondary, custom_id="btn_assumir")
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode assumir!", ephemeral=True)
            return
        msg_id = interaction.message.id
        ja_assumido = atendimento_assumido.get(msg_id)
        if ja_assumido and ja_assumido != interaction.user.id:
            await interaction.response.send_message(f"❌ Esse ticket já foi assumido por <@{ja_assumido}>!", ephemeral=True)
            return
        if ja_assumido == interaction.user.id:
            await interaction.response.send_message("Você já assumiu esse ticket!", ephemeral=True)
            return
        atendimento_assumido[msg_id] = interaction.user.id
        embed = interaction.message.embeds[0]
        desc = embed.description
        cliente = "N/A"
        ticket = "N/A"
        pedido = "Ver no ticket"
        for l in desc.split("\n"):
            if "Cliente:" in l:
                cliente = l.replace("➤ **Cliente:**", "").strip()
            if "Ticket:" in l:
                ticket = l.replace("➤ **Ticket:**", "").strip()
        if "**Pedido:**" in desc:
            pedido = desc.split("**Pedido:**")[-1].replace("──── ✦", "").replace("SD MARKET", "").replace("Sua confiança, nossa prioridade.", "").strip()
        novo = discord.Embed(title="TICKET EM ATENDIMENTO | SD MARKET", description=f"✦ Ticket em atendimento.\n\n➤ **Cliente:** {cliente}\n➤ **Atendente:** {interaction.user.mention}\n➤ **Ticket:** {ticket}\n\n──── ✦\n**Pedido:**\n{pedido}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        novo.set_footer(text=f"SD MARKET • Assumido por {interaction.user.display_name}")
        view_nova = ViewAtendimento()
        for item in view_nova.children:
            if item.custom_id == "btn_assumir":
                item.disabled = True
                item.label = f"Assumido por {interaction.user.display_name}"
        await interaction.message.edit(embed=novo, view=view_nova)
        await interaction.response.send_message("✅ Você assumiu o atendimento!", ephemeral=True)
    @discord.ui.button(label="Passar Atendimento", style=discord.ButtonStyle.secondary, custom_id="btn_passar_atendimento")
    async def passar(self, interaction: discord.Interaction, button: discord.ui.Button):
        msg_id = interaction.message.id
        ja_assumido = atendimento_assumido.get(msg_id)
        if not ja_assumido:
            await interaction.response.send_message("Ninguém assumiu esse ticket ainda!", ephemeral=True)
            return
        if ja_assumido != interaction.user.id and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(f"Só quem assumiu (<@{ja_assumido}>) ou um ADM pode passar!", ephemeral=True)
            return
        del atendimento_assumido[msg_id]
        embed = interaction.message.embeds[0]
        desc = embed.description
        cliente = "N/A"
        ticket = "N/A"
        pedido = "Ver no ticket"
        for l in desc.split("\n"):
            if "Cliente:" in l:
                cliente = l.replace("➤ **Cliente:**", "").strip()
            if "Ticket:" in l:
                ticket = l.replace("➤ **Ticket:**", "").strip()
        if "**Pedido:**" in desc:
            pedido = desc.split("**Pedido:**")[-1].replace("──── ✦", "").replace("SD MARKET", "").replace("Sua confiança, nossa prioridade.", "").strip()
        novo = discord.Embed(title="TICKET ABERTO | SD MARKET", description=f"✦ Ticket aberto - aguardando atendimento.\n\n➤ **Cliente:** {cliente}\n➤ **Ticket:** {ticket}\n➤ **Qtd / Método:** {pedido}\n\n──── ✦\nSD MARKET", color=PRETO)
        novo.set_footer(text="SD MARKET • Aguardando atendimento")
        await interaction.message.edit(embed=novo, view=ViewAtendimento())
        await interaction.response.send_message("✅ Você passou o atendimento!", ephemeral=True)

class ViewPainelCompra(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Robux", style=discord.ButtonStyle.secondary, emoji="<:robux:1580366805069734079>", custom_id="btn_comprar_robux")
    async def comprar_robux(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalTicket())

class ModalTicket(discord.ui.Modal, title="Pedido SD MARKET"):
    nick = discord.ui.TextInput(label="Seu Nick no Roblox", placeholder="Ex: user123", required=True)
    quantidade = discord.ui.TextInput(label="Quantidade", placeholder="Ex: 199 Robux", required=True)
    metodo = discord.ui.TextInput(label="Método - Pass ou Plus?", placeholder="Ex: Game Pass ou Plus", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        categoria_pag = bot.get_channel(ID_CATEGORIA_PAGAMENTO)
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        cargo_atendente = guild.get_role(ID_ATENDENTE)
        if cargo_atendente:
            overwrites[cargo_atendente] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        nome_canal = self.nick.value.lower().replace(" ", "-").replace("_", "-")
        nome_canal = "".join(c for c in nome_canal if c.isalnum() or c == "-")
        if not nome_canal:
            nome_canal = interaction.user.name
        canal = await guild.create_text_channel(f"ticket-{nome_canal}", category=categoria_pag, overwrites=overwrites)
        calc = calcular_valor_base(self.quantidade.value, self.metodo.value)
        if calc:
            qtd_num, valor_float, nome_metodo = calc
            valor_txt = f"{valor_float:.2f}".replace(".", ",")
        else:
            valor_float = 0.0
            valor_txt = "A confirmar"
        info_ticket[canal.id] = {
            "cliente": f"{interaction.user.mention} ({self.nick.value})",
            "cliente_mention": interaction.user.mention,
            "nick": self.nick.value,
            "quantidade": self.quantidade.value,
            "metodo": self.metodo.value,
            "desconto": False,
            "valor": valor_txt,
            "valor_float": valor_float,
            "print_link": "Sem print - confirmar no ticket",
            "pedido": f"Nick: {self.nick.value} | Qtd: {self.quantidade.value} | Método: {self.metodo.value}",
            "cliente_obj": interaction.user
        }
        embed_boas = discord.Embed(
            title="➜ TICKET DE COMPRA | SD MARKET",
            description=f"Seja bem-vindo(a), {interaction.user.mention}!\nSeu ticket foi aberto para **{self.quantidade.value}** via **{self.metodo.value}**.\n\n**✦ Antes de pedir:**\n• **# preços** — tabela de valores\n• **# calculadora** — simule o valor dos Robux\n\nAguarde um atendente, nossa equipe já vai te atender.\n\n───── ✦\n**SD MARKET**\n*Sua confiança, nossa prioridade.*",
            color=PRETO
        )
        embed_boas.set_thumbnail(url=interaction.user.display_avatar.url)
        await canal.send(embed=embed_boas)
        embed_pv_aberto = discord.Embed(
            title="TICKET ABERTO | SD MARKET",
            description=f"✦ Olá, **{interaction.user.display_name}**!\n\nSeu ticket foi aberto com sucesso!\n\n**Nick:** {self.nick.value}\n**Pedido:** {self.quantidade.value} via {self.metodo.value}\n**Valor estimado:** R$ {valor_txt}\n**Ticket:** {canal.mention}\n\n➤ Aguarde um atendente te chamar no ticket.\n➤ Fique de olho no seu PV e no ticket.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.",
            color=PRETO
        )
        await enviar_pv(interaction.user, embed_pv_aberto)
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_atend = discord.Embed(title="📩 Novo ticket aberto", description=f"📩 **Novo ticket aberto!** {canal.mention}\n\n➤ **Cliente:** {interaction.user.mention}\n➤ **Nick:** {self.nick.value}\n➤ **Qtd:** {self.quantidade.value} | **Método:** {self.metodo.value}", color=PRETO)
            embed_atend.set_thumbnail(url=interaction.user.display_avatar.url)
            await canal_atend.send(embed=embed_atend, view=ViewAtendimento())
        await interaction.response.send_message(f"Ticket criado! Vá para {canal.mention}", ephemeral=True)

@bot.event
async def on_command_error(ctx, error):
    print(f"ERRO NO COMANDO {ctx.command}: {error}")

@bot.command(name="teste")
async def cmd_teste(ctx):
    await ctx.send(f"Bot tá funcionando! Oi {ctx.author.mention}")

@bot.command(name="compre")
async def cmd_compre(ctx):
    if ctx.author.id != ID_DONO:
        await ctx.send("❌ Só o dono pode usar!", delete_after=5)
        return
    try:
        await ctx.message.delete()
    except:
        pass
    canal_compre = ctx.channel
    async for m in canal_compre.history(limit=20):
        try:
            await m.delete()
        except:
            pass
    embed_ticket = discord.Embed(
        title="➜ TICKET DE COMPRA | SD MARKET",
        description="Seja bem-vindo(a) à **SD MARKET**!\nSelecione o produto abaixo e aguarde um atendente.\n\n**✦ Antes de pedir:**\n• **# preços** — tabela de valores\n• **# calculadora** — simule o valor dos Robux\n\nApós a confirmação do pedido, nossa equipe dará continuidade e fará sua entrega dentro do prazo.\n\n───── ✦\n**SD MARKET**\n*Sua confiança, nossa prioridade.*",
        color=PRETO
    )
    embed_ticket.set_image(url=LINK_BANNER_COMPRE)
    embed_ticket.set_footer(text="SD MARKET • Copyright - Todos os direitos reservados")
    await canal_compre.send(embed=embed_ticket, view=ViewPainelCompra())
    await ctx.send(f"Ticket enviado aqui em {canal_compre.mention}!", delete_after=5)

@bot.command(name="call")
async def cmd_call(ctx):
    if ctx.author.id != ID_DONO:
        await ctx.send("❌ Só o dono pode usar!", delete_after=5)
        return
    canal = bot.get_channel(ID_CALL_FIXA)
    if not canal:
        await ctx.send(f"Não achei a call {ID_CALL_FIXA}! Vê se o ID tá certo.", delete_after=10)
        return
    await ctx.send(f"Tentando entrar em {canal.mention} - tipo: {canal.type} - olha o log do Render!", delete_after=10)
    try:
        vc = ctx.guild.voice_client
        if vc is None:
            await canal.connect()
        else:
            await vc.move_to(canal)
        await ctx.send("✅ Entrei na call!", delete_after=10)
    except Exception as e:
        await ctx.send(f"❌ Erro pra entrar: `{e}`", delete_after=15)
        print(f"❌ ERRO CALL TESTE: {e}")

@bot.command()
async def setup(ctx):
    if ctx.author.id != ID_DONO:
        await ctx.send("❌ Só o dono pode usar o !setup!", delete_after=5)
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
        e1 = discord.Embed(title="✦ REGRAS OFICIAIS | SD MARKET", description="Seja muito bem-vindo(a) à **SD MARKET**!\n\nPara garantir um ambiente seguro, respeitoso e organizado, estabelecemos algumas diretrizes que devem ser respeitadas por todos os membros. A permanência em nosso servidor representa a concordância com as regras descritas abaixo.\n\n────── ✦ ──────\n\n**01. Respeito e Convivência**\n\nTodos os membros devem manter uma postura respeitosa e cordial dentro do servidor. Não serão tolerados comportamentos ofensivos, discriminação, racismo, homofobia, xenofobia, ameaças, provocações ou qualquer manifestação de preconceito e discurso de ódio.\n\n**02. Privacidade e Segurança**\n\nA privacidade de todos deve ser respeitada. É expressamente proibido divulgar, compartilhar ou expor informações pessoais de terceiros sem autorização. Qualquer tentativa de vazamento de dados, exposição ou violação de privacidade poderá resultar em banimento imediato.\n\n**03. Conteúdo Impróprio**\n\nNão será permitido o envio ou compartilhamento de conteúdos sexuais, explícitos, violentos ou inadequados. Essa restrição se aplica a mensagens, imagens, vídeos, nomes de usuário, apelidos e fotos de perfil, independentemente do canal utilizado.\n\n**04. Organização dos Canais**\n\nCada canal possui uma finalidade específica e deve ser utilizado corretamente. Não serão permitidos spam, flood, mensagens repetitivas ou qualquer comportamento que prejudique a organização do servidor. Dúvidas, solicitações e assuntos relacionados às compras devem ser direcionados aos canais apropriados.\n\n**05. Divulgação e Publicidade**\n\nÉ proibida a divulgação de lojas, servidores, comunidades, produtos ou serviços externos sem autorização prévia da administração. O compartilhamento de convites, propagandas ou mensagens promocionais não autorizadas poderá resultar na remoção do conteúdo e na aplicação de penalidades.\n\n**06. Compras e Responsabilidades**\n\nTodas as compras realizadas na SD MARKET estão sujeitas aos Termos de Compra estabelecidos pela loja. É responsabilidade do cliente ler e compreender as condições antes de realizar qualquer pagamento. Para evitar problemas, todas as negociações devem ocorrer pelos canais oficiais da loja. Em caso de dúvidas, atrasos ou dificuldades relacionadas a um pedido, o cliente deverá entrar em contato com a equipe por meio do suporte oficial.\n\n**07. Conduta com a Equipe**\n\nTodos os membros devem respeitar os administradores, moderadores e demais integrantes da equipe. Orientações da administração devem ser seguidas, e qualquer problema deverá ser comunicado de maneira educada e pelos canais adequados. É proibido se passar por integrantes da equipe ou utilizar indevidamente seus nomes e cargos.\n\n**08. Diretrizes do Discord**\n\nTodos os participantes devem cumprir os Termos de Serviço e as Diretrizes da Comunidade do Discord. A idade mínima exigida para utilizar a plataforma no Brasil é de 13 anos, respeitadas as demais exigências aplicáveis.\n\n**09. Penalidades e Medidas Disciplinares**\n\nO descumprimento de qualquer regra poderá resultar em advertência, silenciamento temporário (mute), expulsão do servidor (kick) ou banimento. A penalidade será determinada pela administração de acordo com a gravidade da infração, podendo casos mais sérios resultar em banimento imediato, sem necessidade de aviso prévio.\n\n────── ✦ ──────\n\n**CONSIDERAÇÕES FINAIS**\n\nA administração da SD MARKET reserva-se o direito de analisar situações não previstas nestas regras e aplicar as medidas necessárias para preservar a segurança, a organização e o bom funcionamento da comunidade.\n\nAs regras poderão ser atualizadas a qualquer momento, sendo responsabilidade de cada membro acompanhar possíveis alterações.\n\n**SD MARKET**\n*Sua confiança, nossa prioridade.*", color=PRETO)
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
    canal_compre = bot.get_channel(ID_COMPRE)
    if canal_compre:
        async for m in canal_compre.history(limit=20):
            try:
                await m.delete()
            except:
                pass
        embed_ticket = discord.Embed(title="➜ TICKET DE COMPRA | SD MARKET", description="Seja bem-vindo(a) à **SD MARKET**!\nSelecione o produto abaixo e aguarde um atendente.\n\n**✦ Antes de pedir:**\n• **# preços** — tabela de valores\n• **# calculadora** — simule o valor dos Robux\n\nApós a confirmação do pedido, nossa equipe dará continuidade e fará sua entrega dentro do prazo.\n\n───── ✦\n**SD MARKET**\n*Sua confiança, nossa prioridade.*", color=PRETO)
        embed_ticket.set_image(url=LINK_BANNER_COMPRE)
        embed_ticket.set_footer(text="SD MARKET • Copyright - Todos os direitos reservados")
        await canal_compre.send(embed=embed_ticket, view=ViewPainelCompra())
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
                    print(f"✅ Entrei na call fixa: {canal.name}")
                elif vc.channel.id != ID_CALL_FIXA:
                    await vc.move_to(canal)
                    print(f"✅ Voltei pra call fixa: {canal.name}")
        except Exception as e:
            print(f"❌ Erro ao entrar na call: {e}")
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
    bot.add_view(ViewPainelCompra())
    bot.add_view(ViewCalcUnificada())
    bot.add_view(ViewAtendimento())
    bot.add_view(ViewSorteio())
    bot.add_view(ViewPainelSorteio())
    bot.add_view(ViewPixCopiaCola("teste", CHAVE_PIX_PADRAO))
    bot.loop.create_task(manter_na_call())

bot.run(TOKEN)
