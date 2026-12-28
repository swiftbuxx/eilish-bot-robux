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
ID_CARGO_CLIENTE = 1584696603124437022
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

# ================= PREÇOS NOVOS - DE 50 EM 50 =================
TABELA_PLUS = {50: 2.30, 100: 4.60, 150: 6.90, 200: 9.20, 250: 11.50, 300: 13.80, 350: 16.10, 400: 18.40, 450: 20.70, 500: 23.00, 550: 25.30, 600: 27.60, 650: 29.90, 700: 32.20, 750: 34.50, 800: 36.80, 850: 39.10, 900: 41.40, 950: 43.70, 1000: 46.00}
TABELA_GAMEPASS_COM_TAXA = {50: 2.30, 100: 4.60, 150: 6.90, 200: 9.20, 250: 11.50, 300: 13.80, 350: 16.10, 400: 18.40, 450: 20.70, 500: 23.00, 550: 25.30, 600: 27.60, 650: 29.90, 700: 32.20, 750: 34.50, 800: 36.80, 850: 39.10, 900: 41.40, 950: 43.70, 1000: 46.00}
TABELA_GAMEPASS_SEM_TAXA = {50: 1.85, 100: 3.70, 150: 5.55, 200: 7.40, 250: 9.25, 300: 11.10, 350: 12.95, 400: 14.80, 450: 16.65, 500: 18.50, 550: 20.35, 600: 22.20, 650: 24.05, 700: 25.90, 750: 27.75, 800: 29.60, 850: 31.45, 900: 33.30, 950: 35.15, 1000: 37.00}

info_ticket = {}
sorteios_ativos = {}

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_channels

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
        valor = TABELA_PLUS.get(qtd, round(qtd * 0.046, 2))
        nome_metodo = "Plus"
    elif "pass" in metodo or "game" in metodo:
        valor = TABELA_GAMEPASS_COM_TAXA.get(qtd, round(qtd * 0.046, 2))
        nome_metodo = "Game Pass"
    else:
        valor = TABELA_PLUS.get(qtd, round(qtd * 0.046, 2))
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
        valor = TABELA_PLUS.get(q, round(q * 0.046, 2))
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
    cargo_cliente = member.guild.get_role(ID_CARGO_CLIENTE)
    if cargo_cliente:
        try:
            await member.add_roles(cargo_cliente, reason="Entrou no servidor - SD MARKET")
        except Exception as e:
            print(f"Erro ao dar cargo Cliente: {e}")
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

@bot.command(name="darcliente")
async def cmd_darcliente(ctx):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Só ADM!", delete_after=5)
        return
    cargo = ctx.guild.get_role(ID_CARGO_CLIENTE)
    if not cargo:
        await ctx.send("Cargo Cliente não encontrado!", delete_after=10)
        return
    count = 0
    for m in ctx.guild.members:
        if m.bot:
            continue
        if cargo not in m.roles:
            try:
                await m.add_roles(cargo, reason="Dar cargo Cliente pra todos")
                count += 1
            except:
                pass
    await ctx.send(f"Cargo Cliente dado pra {count} pessoas!", delete_after=10)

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
    if channel.name.startswith("ticket-") or channel.name.startswith("entrega-") or channel.name.startswith("aprovado-") or channel.name.startswith("pago-"):
        return
    try:
        await channel.edit(sync_permissions=False)
        await channel.set_permissions(guild.default_role, read_messages=False)
        await channel.set_permissions(cargo_membro, read_messages=True, send_messages=True)
    except:
        pass

# ================= TICKET =================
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

class ViewAssumirAtendimento(discord.ui.View):
    def __init__(self, canal_ticket_id):
        super().__init__(timeout=None)
        self.canal_ticket_id = canal_ticket_id
    @discord.ui.button(label="Assumir Ticket", style=discord.ButtonStyle.secondary, custom_id="btn_assumir_atendimento")
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode assumir!", ephemeral=True)
            return
        dados = info_ticket.get(self.canal_ticket_id, {})
        atendente_atual = dados.get("atendente_id")
        if atendente_atual and atendente_atual != interaction.user.id:
            atendente = interaction.guild.get_member(atendente_atual)
            nome = atendente.mention if atendente else "outro atendente"
            await interaction.response.send_message(f"Esse ticket já foi assumido por {nome}!", ephemeral=True)
            return
        dados["atendente_id"] = interaction.user.id
        dados["atendente_mention"] = interaction.user.mention
        info_ticket[self.canal_ticket_id] = dados
        button.disabled = True
        button.label = f"Assumido por {interaction.user.display_name}"
        button.style = discord.ButtonStyle.secondary
        try:
            await interaction.message.edit(view=self)
        except:
            pass
        await interaction.response.send_message("Você assumiu esse ticket!", ephemeral=True)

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
        info_ticket[canal.id] = {"cliente_mention": interaction.user.mention, "nick": nick_automatico, "quantidade": self.quantidade.value, "metodo": self.metodo.value, "valor": valor_txt, "valor_float": valor_float, "cliente_obj": interaction.user, "tipo": "COMPRA", "atendente_id": None, "vendas_enviado": False}
        embed = discord.Embed(title="TICKET DE COMPRA | SD MARKET", description=f"✦ Obrigado por escolher a **SD MARKET**, {interaction.user.mention}!\n\nÉ um prazer ter você aqui. Seu pedido foi registrado com sucesso, confira abaixo:\n\n➤ **Nick no Roblox:** {nick_automatico}\n➤ **Quantidade que você quer receber:** {self.quantidade.value} Robux\n➤ **Método:** {nome_metodo}\n\nAguarde um atendente, nossa equipe já vai te atender e gerar seu PIX.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        await canal.send(embed=embed, view=ViewControleTicket())
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_atend = discord.Embed(title="Novo ticket - COMPRA", description=f"**Novo ticket!** {canal.mention}\n\n➤ **Cliente:** {interaction.user.mention}\n➤ **Nick:** {nick_automatico}\n➤ **Qtd:** {self.quantidade.value} Robux\n➤ **Método:** {nome_metodo}\n➤ **Valor:** R$ {valor_txt}", color=PRETO)
            await canal_atend.send(embed=embed_atend, view=ViewAssumirAtendimento(canal.id))
        await interaction.response.send_message(f"Ticket criado! Vá para {canal.mention}", ephemeral=True)

class SelectPainelTicket(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Robux via Plus", description="Comprar Robux sem taxa - recebe 100%", value="robux_plus"),
            discord.SelectOption(label="Robux via Game Pass", description="Comprar Robux por Game Pass - recebe 70%", value="robux_gamepass"),
        ]
        super().__init__(placeholder="Selecione uma opção...", min_values=1, max_values=1, options=options, custom_id="select_painel_ticket_novo")
    async def callback(self, interaction: discord.Interaction):
        escolha = self.values[0]
        if escolha == "robux_plus":
            await interaction.response.send_modal(ModalCompraTicket(metodo_padrao="Plus", titulo="Robux via Plus - SD MARKET"))
        elif escolha == "robux_gamepass":
            await interaction.response.send_modal(ModalCompraTicket(metodo_padrao="Game Pass", titulo="Robux via Game Pass - SD MARKET"))

class ViewPainelTicketNovo(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelectPainelTicket())

def embed_painel_ticket():
    embed = discord.Embed(title="TICKET DE COMPRA | SD MARKET", description="✦ Seja bem-vindo(a) à **SD MARKET**!\nSelecione uma opção abaixo para abrir seu ticket e aguarde um atendente.\n\n➤ **Antes de pedir:**\n➤ **# preços** — tabela de valores\n➤ **# calculadora** — simule o valor dos Robux\n\n➤ **Robux via Plus** — sem taxa, recebe 100%\n➤ **Robux via Game Pass** — recebe 70%\n\nApós a confirmação do pedido, nossa equipe dará continuidade e fará sua entrega dentro do prazo.\n\n───── ✦\n**SD MARKET**\n*Sua confiança, nossa prioridade.*", color=PRETO)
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

async def enviar_para_vendas(membro, quantidade, metodo, valor_float, canal_ticket_id=None):
    if canal_ticket_id is not None:
        dados_t = info_ticket.get(canal_ticket_id, {})
        if dados_t.get("vendas_enviado"):
            return False
    canal_vendas = bot.get_channel(CANAL_VENDAS)
    if canal_vendas is None:
        return False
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
    if canal_ticket_id is not None:
        if canal_ticket_id in info_ticket:
            info_ticket[canal_ticket_id]["vendas_enviado"] = True
    return True

async def mover_para_entrega(channel):
    dados = info_ticket.get(channel.id, {})
    if channel.id in info_ticket:
        info_ticket[channel.id]["status"] = "APROVADO"
    qtd_txt = dados.get("quantidade", "Não informado")
    metodo_txt = dados.get("metodo", "Não informado")
    valor_txt = str(dados.get("valor", "A confirmar")).replace("R$", "").strip()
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
        description=f"✦ Seu pagamento foi confirmado com sucesso!\n\n**RESUMO**\n➤ **Robux:** {qtd_txt}\n➤ **Método:** {metodo_txt}\n➤ **Valor pago:** R$ {valor_txt}\n\n➤ Aguarde um moderador que ele irá pagar os robux.\n\n──── ✦\nSD MARKET",
        color=PRETO
    )
    embed.set_footer(text="SD MARKET • Ticket Aprovado")
    if cliente_obj is not None:
        try:
            embed.set_thumbnail(url=cliente_obj.display_avatar.url)
        except:
            pass
    await channel.send(embed=embed)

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
    await enviar_para_vendas(membro, quantidade, metodo, valor_float, canal_ticket_id=ctx.channel.id)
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
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("aprovado-") and not ctx.channel.name.startswith("entrega-") and not ctx.channel.name.startswith("pago-"):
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
    val_tmp = str(dados_tmp.get("valor", "")).replace("R$", "").strip()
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
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("entrega-") and not ctx.channel.name.startswith("aprovado-") and not ctx.channel.name.startswith("pago-"):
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
    val_tmp = str(dados_tmp.get("valor", "")).replace("R$", "").strip()
    embed = discord.Embed(title="PEDIDO ENTREGUE | SD MARKET", description=f"✦ {membro.mention} seu pedido foi concluído!\n\n➤ **Produto entregue:** {qtd_tmp}\n➤ **Valor pago:** R$ {val_tmp}\n\n──── ✦\nObrigado por comprar na SD MARKET!\n\nSe puder, deixe sua avaliação em <#{ID_AVALIACAO}>\n\nSD MARKET", color=PRETO)
    embed.set_thumbnail(url=membro.display_avatar.url)
    await ctx.send(embed=embed)
    cargo = ctx.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
    if cargo:
        try:
            await membro.add_roles(cargo)
        except:
            pass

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
                valor_float = round(q * 0.046, 2)
            else:
                valor_float = 0.0
    try:
        await ctx.channel.edit(name="pago-✅")
    except:
        try:
            await ctx.channel.edit(name="pago")
        except:
            pass
    enviado = await enviar_para_vendas(membro, quantidade, metodo, valor_float, canal_ticket_id=ctx.channel.id)
    valor_txt = f"R$ {valor_float:.2f}".replace(".", ",")
    embed_pv = discord.Embed(title="Obrigado pela compra!", description=f"✦ Olá, **{membro.display_name}**!\n\nObrigado pela compra e pela confiança na SD MARKET!\n\n➤ **Produto:** {quantidade} Robux via {metodo}\n➤ **Valor pago:** {valor_txt}\n\nSe precisar de suporte, nossa equipe está à disposição.\n**Conte como foi sua experiência: deixe sua avaliação no canal abaixo.**\n\nSD MARKET", color=PRETO)
    await enviar_pv(membro, embed_pv)
    if enviado:
        await ctx.send(f"Postado em <#{CANAL_VENDAS}> e PV enviado pra {membro.mention}!", delete_after=10)
    else:
        await ctx.send(f"Vendas já tinha sido postado, só mandei o PV pra {membro.mention}!", delete_after=10)

@bot.command(name="venda")
async def cmd_venda(ctx, *args):
    await cmd_aprovado(ctx, *args)

@bot.command(name="fechar")
async def cmd_fechar(ctx):
    try:
        await ctx.message.delete()
    except:
        pass
    if not ctx.channel.name.startswith("ticket-") and not ctx.channel.name.startswith("entrega-") and not ctx.channel.name.startswith("aprovado-") and not ctx.channel.name.startswith("pago-"):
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
    embed_termos = discord.Embed(
    title="TERMOS E RESPONSABILIDADES | SD MARKET",
    description="""✦ Ao realizar uma compra em nossa loja, o cliente declara estar ciente e de acordo com os seguintes termos e condições:

**01. Pagamento**

A entrega do pedido será iniciada somente após a confirmação do pagamento pela nossa equipe.

**02. Reembolso**

O reembolso será realizado em até 48 horas, exclusivamente em casos de não entrega por responsabilidade da loja, respeitando os direitos previstos em lei.

**03. Prazo de Entrega**

O prazo máximo para entrega é de até 72 horas após a confirmação do pagamento.

**04. Responsabilidades**

A SD MARKET compromete-se a realizar a entrega dentro do prazo estabelecido e oferecer suporte durante o processo. O cliente deverá fornecer informações corretas e conferir todos os dados do pedido antes de efetuar o pagamento.

**05. Cancelamento**

O cancelamento poderá ser solicitado antes do início do processo de entrega. Após a entrega, não serão aceitos cancelamentos por arrependimento, ressalvados os direitos previstos em lei.

**06. Dados do Cliente**

É de inteira responsabilidade do comprador conferir seu nome de usuário (nick) do Roblox e todas as informações fornecidas antes de finalizar a compra.

**07. Atendimento e Tickets**

Tickets que permanecerem sem resposta por mais de 48 horas poderão ser encerrados pela equipe da loja.

**08. Robux Pendente**

Compras realizadas via Gamepass poderão apresentar um período de pendência de 3 a 7 dias, conforme os prazos e as regras estabelecidos pela Roblox.

**09. Limites Diários e Mensais**

Antes de realizar qualquer compra, o cliente deverá verificar atentamente seus limites diários e mensais de recebimento de Robux. Caso o limite seja atingido, o prazo de entrega poderá ser estendido até que o recebimento seja permitido. A loja não se responsabiliza por atrasos decorrentes desses limites.

**10. Segurança e Condições Gerais**

- Menores de idade deverão possuir autorização dos responsáveis legais.
- Tentativas de fraude ou chargeback indevido poderão resultar em banimento.
- A SD MARKET é uma loja independente, sem vínculo oficial com a Roblox Corporation.

──── ✦ ────

**SD MARKET**

*Transparência, segurança e compromisso em cada negociação.*""",
    color=discord.Color.black()
)        
        await canal_termos.send(embed=embed_termos)    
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
    bot.add_view(ViewPixCopiaCola("teste", CHAVE_PIX_PADRAO))
    bot.add_view(ViewAssumirAtendimento(0))
    bot.loop.create_task(manter_na_call())
    await bot.change_presence(activity=discord.CustomActivity(name="Sorteios e eventos toda semana!", emoji="🎁"))
# ================= BOT 2 - TUDO JUNTO SAINT D'OR =================
import json, requests
from datetime import timedelta
TOKEN2 = os.getenv("DISCORD_TOKEN2")
bot2 = commands.Bot(command_prefix="!", intents=discord.Intents.all())

PRETO = 0x000000
BRANCO = 0xFFFFFF

ID_MOSTRUARIO = 1586104831096127488
ID_SOFTBAN = 1586104638665392290
ID_VELHA = 1586104734023155722
ID_INVITES = 1581827532565774386
ID_CONTAGEM = 1586104948788035665
ID_SUPORTE = 1581827646222901470
ID_CARGO_SUPORTE = 1586121396332011600
ID_CATEGORIA_SUPORTE = 1573223104996581476
ID_SORTEIO = 1586164367903162490
ID_PAINEL_SORTEIO = 1579960079166345378
ID_CARGO_MEMBROS = 1584714407831932988

def carregar(nome, padrao):
    if os.path.exists(nome):
        with open(nome) as f: return json.load(f)
    return padrao
def salvar(nome, dados):
    with open(nome, "w") as f: json.dump(dados, f)

vinculos = carregar("vinculos.json", {})
convites_contagem = carregar("convites.json", {})
contagem = carregar("contagem.json", {"numero": 0})
cache_convites = {}
sorteio_pendente = {}
sorteios_ativos = {}
sorteios_finalizados = {}
call2_ligada = False
painel_velha_id = None

async def marcar_resgatou(pendente):
    canal_sorteio=bot2.get_channel(pendente["canal_id"])
    if canal_sorteio:
        try:
            aviso=await canal_sorteio.fetch_message(pendente["aviso_id"])
            await aviso.reply("Resgatou!")
        except:
            await canal_sorteio.send("Resgatou!")
    pendente["evento"].set()

# ---------- SUPORTE ----------
class FecharSuporte(discord.ui.View):
    def __init__(self, mostrar_resgate=False):
        super().__init__(timeout=None)
        if not mostrar_resgate:
            for item in list(self.children):
                if item.custom_id=="resgatar_premio2":
                    self.remove_item(item)
    @discord.ui.button(label="✦ Resgatar prêmio", style=discord.ButtonStyle.secondary, custom_id="resgatar_premio2")
    async def resgatar(self, interaction, button):
        pendente=sorteio_pendente.get(interaction.user.id)
        if not pendente:
            await interaction.response.send_message("Você não tem prêmio pra resgatar! Só quem ganhou o sorteio consegue usar esse botão.", ephemeral=True); return
        sorteio_pendente.pop(interaction.user.id, None)
        await marcar_resgatou(pendente)
        await interaction.response.send_message(f"✦ Prêmio '{pendente['premio']}' resgatado! A equipe já vai te entregar aqui no ticket.")
    @discord.ui.button(label="✦ Fechar ticket", style=discord.ButtonStyle.secondary, custom_id="fechar_suporte2")
    async def fechar(self, interaction, button):
        await interaction.response.send_message("Fechando em 5 segundos...", ephemeral=True)
        await asyncio.sleep(5)
        try: await interaction.channel.delete()
        except: pass

class MenuSuporte(discord.ui.Select):
    def __init__(self):
        options=[discord.SelectOption(label="✦ Fazer denúncia", value="denuncia"),
                 discord.SelectOption(label="✦ Reportar bug", value="bug"),
                 discord.SelectOption(label="✦ Resgatar prêmio de sorteio", value="premio"),
                 discord.SelectOption(label="✦ Outra opção / Fale conosco", value="outro")]
        super().__init__(placeholder="✦ Selecione uma categoria", options=options, custom_id="menu_suporte2")
    async def callback(self, interaction):
        guild=interaction.guild
        for c in guild.text_channels:
            if c.topic==f"suporte:{interaction.user.id}":
                await interaction.response.send_message(f"Você já tem suporte aberto: {c.mention}", ephemeral=True); return
        perms={guild.default_role:discord.PermissionOverwrite(view_channel=False),
               interaction.user:discord.PermissionOverwrite(view_channel=True, send_messages=True),
               guild.me:discord.PermissionOverwrite(view_channel=True, send_messages=True)}
        for cargo in guild.roles:
            if cargo.id not in [ID_CARGO_SUPORTE, ID_ATENDENTE] and not cargo.permissions.administrator:
                perms[cargo]=discord.PermissionOverwrite(view_channel=False)
        for cargo_id in [ID_CARGO_SUPORTE, ID_ATENDENTE]:
            cargo=guild.get_role(cargo_id)
            if cargo: perms[cargo]=discord.PermissionOverwrite(view_channel=True, send_messages=True)
        canal=await guild.create_text_channel(name=f"{self.values[0]}-{interaction.user.name}", category=guild.get_channel(ID_CATEGORIA_SUPORTE), overwrites=perms, topic=f"suporte:{interaction.user.id}")
        await canal.edit(sync_permissions=False, overwrites=perms)
        textos={
            "denuncia": ("✦ DENÚNCIA | SAINT D'OR MARKET", "Descreva sua denúncia com detalhes para que nossa equipe possa avaliar o caso."),
            "bug": ("✦ REPORTAR BUG | SAINT D'OR MARKET", "Encontrou algum erro no bot? Descreva o problema para que possamos corrigi-lo."),
            "premio": ("✦ RESGATAR PRÊMIO | SAINT D'OR MARKET", "Ganhou algum prêmio? Informe os detalhes para que nossa equipe possa verificar seu resgate.\n\nClique no botão **Resgatar prêmio** aqui embaixo para confirmar seu resgate."),
            "outro": ("✦ OUTROS ASSUNTOS | SAINT D'OR MARKET", "Descreva sua dúvida ou solicitação. Um moderador irá atendê-lo assim que possível."),
        }
        titulo, descricao=textos.get(self.values[0], textos["outro"])
        embed=discord.Embed(title=titulo, description=f"Olá {interaction.user.mention}!\n\n{descricao}", color=PRETO)
        await canal.send(content=interaction.user.mention, embed=embed, view=FecharSuporte(mostrar_resgate=(self.values[0]=="premio")))
        await interaction.response.send_message(f"Ticket criado: {canal.mention}", ephemeral=True)

class PainelSuporte(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None); self.add_item(MenuSuporte())

@bot2.command(name="painelsuporte")
async def cmd_painelsuporte(ctx):
    if ctx.author.id!=ID_DONO: return
    try: await ctx.message.delete()
    except: pass
    embed=discord.Embed(title="✦ SUPORTE | SAINT D'OR MARKET", description="Selecione uma das opções abaixo para receber atendimento:\n\n➤ **Fazer denúncia** - Relate alguma irregularidade.\n➤ **Reportar bug** - Informe algum erro no servidor.\n➤ **Resgatar prêmio de sorteio** - Solicite seu prêmio.\n➤ **Outra opção / Fale conosco** - Tire dúvidas ou solicite suporte.\n\n──── ✦\n\n**SAINT D'OR MARKET**\nSua confiança, nossa prioridade.", color=PRETO)
    await ctx.send(embed=embed, view=PainelSuporte())

# ---------- AVATAR / MOSTRUARIO ----------
@bot2.command(name="avatar")
async def cmd_avatar(ctx, *, usuario: str = None):
    if not usuario:
        await ctx.send("Usa assim: `!avatar seu_nick_do_roblox`", delete_after=5); return
    r=requests.post("https://users.roblox.com/v1/usernames/users", json={"usernames":[usuario],"excludeBannedUsers":True}).json()
    if not r["data"]:
        await ctx.send("Não achei esse nick no Roblox.", delete_after=5); return
    roblox_id=r["data"][0]["id"]
    foto=requests.get(f"https://thumbnails.roblox.com/v1/users/avatar?userIds={roblox_id}&size=720x720&format=Png").json()["data"][0]["imageUrl"]
    try: await ctx.message.delete()
    except: pass
    embed=discord.Embed(description="Use `!avatar seu_nick` para enviar o seu!", color=BRANCO)
    embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.display_avatar.url)
    embed.set_image(url=foto)
    embed.set_footer(text=f"{ctx.author.name} | {ctx.author.id}")
    await ctx.send(embed=embed)

# ---------- JOGO DA VELHA ----------
def melhor_jogada(tabuleiro):
    def vencedor(t):
        linhas=t+[[t[0][i],t[1][i],t[2][i]] for i in range(3)]+[[t[0][0],t[1][1],t[2][2]],[t[0][2],t[1][1],t[2][0]]]
        for l in linhas:
            if sum(l)==3: return 1
            if sum(l)==-3: return -1
        return 0 if all(c!=0 for l in t for c in l) else None
    def minimax(t, vez_bot):
        v=vencedor(t)
        if v is not None: return -v
        notas=[]
        for y in range(3):
            for x in range(3):
                if t[y][x]==0:
                    t[y][x]=-1 if vez_bot else 1
                    notas.append(minimax(t, not vez_bot))
                    t[y][x]=0
        return max(notas) if vez_bot else min(notas)
    melhor=None; melhor_nota=-999
    for y in range(3):
        for x in range(3):
            if tabuleiro[y][x]==0:
                tabuleiro[y][x]=-1
                nota=minimax(tabuleiro, False)
                tabuleiro[y][x]=0
                if nota>melhor_nota:
                    melhor_nota=nota; melhor=(x,y)
    return melhor

class BotaoVelha(discord.ui.Button):
    def __init__(self,x,y):
        super().__init__(label="ㅤㅤ⬜ㅤㅤ", style=discord.ButtonStyle.secondary, row=y); self.x=x; self.y=y
    async def callback(self, interaction):
        view=self.view
        if view.acabou or view.tabuleiro[self.y][self.x]!=0: return
        if view.jogador2:
            vez = view.jogador if view.turno==1 else view.jogador2
            if interaction.user.id!=vez.id:
                await interaction.response.send_message(f"Não é sua vez! Agora é a vez de {vez.mention}", ephemeral=True); return
            view.tabuleiro[self.y][self.x]=view.turno
            self.label="ㅤㅤ❌ㅤㅤ" if view.turno==1 else "ㅤㅤ⭕ㅤㅤ"; self.disabled=True
            view.turno = -view.turno
            if view.verificar(): view.fim()
            await interaction.response.edit_message(content=view.texto(), view=view); return
        if interaction.user.id!=view.jogador.id:
            await interaction.response.send_message("Esse jogo não é seu! Usa `!velha`", ephemeral=True); return
        view.tabuleiro[self.y][self.x]=1; self.label="ㅤㅤ❌ㅤㅤ"; self.disabled=True
        if view.verificar():
            view.fim(); await interaction.response.edit_message(content=view.texto(), view=view); return
        jogada=melhor_jogada(view.tabuleiro)
        if jogada:
            bx,by=jogada; view.tabuleiro[by][bx]=-1
            for i in view.children:
                if i.x==bx and i.y==by: i.label="ㅤㅤ⭕ㅤㅤ"; i.disabled=True
        if view.verificar(): view.fim()
        await interaction.response.edit_message(content=view.texto(), view=view)

class JogoVelha(discord.ui.View):
    def __init__(self,jogador,jogador2=None,canal=None):
        super().__init__(timeout=300); self.jogador=jogador; self.jogador2=jogador2; self.canal=canal
        self.tabuleiro=[[0]*3 for _ in range(3)]; self.acabou=False; self.turno=1
        for y in range(3):
            for x in range(3): self.add_item(BotaoVelha(x,y))
    def verificar(self):
        t=self.tabuleiro; linhas=t+[[t[0][i],t[1][i],t[2][i]] for i in range(3)]+[[t[0][0],t[1][1],t[2][2]],[t[0][2],t[1][1],t[2][0]]]
        for l in linhas:
            if sum(l)==3: return "jogador"
            if sum(l)==-3: return "jogador2"
        return "empate" if all(c!=0 for l in t for c in l) else None
    def fim(self):
        if self.acabou: return
        self.acabou=True
        for i in self.children: i.disabled=True
        if self.canal and self.canal.id==ID_VELHA:
            async def painel_depois():
                await asyncio.sleep(30)
                await enviar_painel_velha(self.canal)
            asyncio.create_task(painel_depois())
    def texto(self):
        if self.jogador2:
            base=f"❌ **Jogador (X):** {self.jogador.mention}\n⭕ **Jogador (O):** {self.jogador2.mention}\n"
            resultado=self.verificar()
            if resultado=="jogador": return base+f"\n🎉 **{self.jogador.mention} ganhou!**"
            if resultado=="jogador2": return base+f"\n🎉 **{self.jogador2.mention} ganhou!**"
            if resultado=="empate": return base+"\n🤝 **Deu velha!**"
            vez=self.jogador if self.turno==1 else self.jogador2
            return base+f"\nVez de: {vez.mention}"
        base=f"❌ **Jogador (X):** {self.jogador.mention}\n⭕ **Bot (O):** SD MARKET\n"
        return base+({"jogador":"\n🎉 **Você ganhou!**","jogador2":"\n🤖 **O bot ganhou!**","empate":"\n🤝 **Deu velha!**"}.get(self.verificar(),""))

TEXTO_PAINEL_VELHA = "❌ **JOGO DA VELHA | SD MARKET**\n\nPrepare sua estratégia e desafie seus amigos ou enfrente o bot da SD MARKET. Será que você consegue vencer?\n\n➤ `!velha` — Inicie uma partida contra o bot.\n➤ `!velha @pessoa` — Desafie outro membro.\n\n**Boa sorte e divirta-se!**"

async def apagar_painel_velha(canal):
    global painel_velha_id
    if painel_velha_id:
        try:
            msg=await canal.fetch_message(painel_velha_id)
            await msg.delete()
        except: pass
        painel_velha_id=None
        return
    async for m in canal.history(limit=50):
        if m.author.id==bot2.user.id and (m.content.startswith("❌ **JOGO DA VELHA | SD MARKET**") or m.content.startswith("❌ **Jogue o Jogo da Velha!**")):
            try: await m.delete()
            except: pass
            break

async def enviar_painel_velha(canal):
    global painel_velha_id
    await apagar_painel_velha(canal)
    msg=await canal.send(TEXTO_PAINEL_VELHA)
    painel_velha_id=msg.id

@bot2.command(name="velha", aliases=["Velha", "VELHA"])
async def cmd_velha(ctx, adversario: discord.Member = None):
    try: await ctx.message.delete()
    except: pass
    if adversario and (adversario.id==ctx.author.id or adversario.bot):
        adversario=None
    if ctx.channel.id==ID_VELHA:
        await apagar_painel_velha(ctx.channel)
    view=JogoVelha(ctx.author, adversario, ctx.channel)
    await ctx.send(view.texto(), view=view)

@bot2.command(name="painelvelha")
async def cmd_painelvelha(ctx):
    if ctx.author.id!=ID_DONO: return
    try: await ctx.message.delete()
    except: pass
    await enviar_painel_velha(ctx.channel)

# ---------- SORTEIO ----------
def parse_tempo_sorteio(texto):
    texto=texto.lower().strip().replace(" ","")
    if texto.isdigit():
        return int(texto)*86400, f"{texto} dia(s)"
    m=re.match(r"(\d+)([smhd])", texto)
    if not m: return None, None
    valor, unidade=int(m.group(1)), m.group(2)
    mult={"s":1,"m":60,"h":3600,"d":86400}[unidade]
    nomes={"s":"segundo(s)","m":"minuto(s)","h":"hora(s)","d":"dia(s)"}
    return valor*mult, f"{valor} {nomes[unidade]}"

class ModalIrPara(discord.ui.Modal, title="Ir Para a Página"):
    pagina=discord.ui.TextInput(label="Número da página", placeholder="Ex: 2", max_length=5, required=True)
    def __init__(self, view_part):
        super().__init__(); self.view_part=view_part
    async def on_submit(self, interaction):
        try: num=int(self.pagina.value)
        except:
            await interaction.response.send_message("Coloca só o número da página!", ephemeral=True); return
        total_paginas=max(1, (len(self.view_part.participantes)+9)//10)
        self.view_part.pagina_atual=min(max(1, num), total_paginas)
        await interaction.response.edit_message(embed=self.view_part.embed(interaction), view=self.view_part)

class ViewParticipantes(discord.ui.View):
    def __init__(self, participantes):
        super().__init__(timeout=300)
        self.participantes=participantes; self.pagina_atual=1; self.mostrar_usuario=False
    def embed(self, interaction):
        total=len(self.participantes)
        total_paginas=max(1, (total+9)//10)
        inicio=(self.pagina_atual-1)*10
        linhas=[]
        for i, uid in enumerate(self.participantes[inicio:inicio+10], start=inicio+1):
            if self.mostrar_usuario:
                membro=interaction.guild.get_member(uid)
                nome=membro.display_name if membro else str(uid)
                linhas.append(f"{i}. **{nome}**")
            else:
                linhas.append(f"{i}. <@{uid}>")
        embed=discord.Embed(description=f"Total de Participantes: **{total}**\n\n"+"\n".join(linhas), color=BRANCO)
        embed.set_author(name=f"Participantes do Sorteio {self.pagina_atual}/{total_paginas}", icon_url=interaction.client.user.display_avatar.url)
        return embed
    @discord.ui.button(label="<<", style=discord.ButtonStyle.secondary)
    async def anterior(self, interaction, button):
        if self.pagina_atual>1: self.pagina_atual-=1
        await interaction.response.edit_message(embed=self.embed(interaction), view=self)
    @discord.ui.button(label="Ir Para", style=discord.ButtonStyle.secondary)
    async def ir_para(self, interaction, button):
        await interaction.response.send_modal(ModalIrPara(self))
    @discord.ui.button(label=">>", style=discord.ButtonStyle.secondary)
    async def proxima(self, interaction, button):
        total_paginas=max(1, (len(self.participantes)+9)//10)
        if self.pagina_atual<total_paginas: self.pagina_atual+=1
        await interaction.response.edit_message(embed=self.embed(interaction), view=self)
    @discord.ui.button(label="Mostrar Usuário", style=discord.ButtonStyle.secondary)
    async def mostrar(self, interaction, button):
        self.mostrar_usuario=not self.mostrar_usuario
        button.label="Mostrar Menção" if self.mostrar_usuario else "Mostrar Usuário"
        await interaction.response.edit_message(embed=self.embed(interaction), view=self)

class ViewSorteio(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    def pegar(self, interaction):
        return sorteios_ativos.get(str(interaction.message.id)) or sorteios_finalizados.get(str(interaction.message.id))
    @discord.ui.button(label="0", emoji="🎁", style=discord.ButtonStyle.secondary, custom_id="sorteio_participar2")
    async def participar(self, interaction, button):
        s=sorteios_ativos.get(str(interaction.message.id))
        if not s:
            await interaction.response.send_message("Esse sorteio já acabou!", ephemeral=True); return
        cargo_membro=discord.utils.get(interaction.guild.roles, name="Membro")
        if cargo_membro and cargo_membro not in interaction.user.roles:
            await interaction.response.send_message("Você precisa aceitar as regras em #regras para participar!", ephemeral=True); return
        if interaction.user.id in s["participantes"]:
            await interaction.response.send_message("Você já tá participando!", ephemeral=True); return
        s["participantes"].append(interaction.user.id)
        button.label=str(len(s["participantes"]))
        await interaction.response.edit_message(view=self)
    @discord.ui.button(label="Participantes", emoji="👥", style=discord.ButtonStyle.secondary, custom_id="sorteio_ver2")
    async def ver_participantes(self, interaction, button):
        s=self.pegar(interaction)
        if not s or not s["participantes"]:
            await interaction.response.send_message("Ninguém entrou ainda!", ephemeral=True); return
        view=ViewParticipantes(s["participantes"])
        await interaction.response.send_message(embed=view.embed(interaction), view=view, ephemeral=True)

async def finalizar_sorteio(canal, msg_id):
    s=sorteios_ativos.get(str(msg_id))
    if not s: return
    await asyncio.sleep(s["segundos"])
    s=sorteios_ativos.pop(str(msg_id), None)
    if not s: return
    sorteios_finalizados[str(msg_id)]=s
    try: msg=await canal.fetch_message(msg_id)
    except: return
    excluidos=[]
    while True:
        agora=int(datetime.now(TZ_BR).timestamp())
        candidatos=[p for p in s["participantes"] if p not in excluidos]
        if not candidatos:
            embed=discord.Embed(title=f"🎁 Sorteio da {s['premio']}!", description=f"Vencedor: Ninguém participou\nOrganizado por: <@{s['autor']}>\n\n**Terminado em | <t:{agora}:F>**", color=PRETO)
            view_final=ViewSorteio()
            view_final.children[0].label=str(len(s["participantes"]))
            view_final.children[0].emoji="🎉"
            view_final.children[0].style=discord.ButtonStyle.secondary
            await msg.edit(content="🎊 **SORTEIO FINALIZADO** 🎊", embed=embed, view=view_final); return
        vencedor_id=random.choice(candidatos)
        vencedor=canal.guild.get_member(vencedor_id)
        embed=discord.Embed(title=f"🎁 Sorteio da {s['premio']}!", description=f"Vencedor: {vencedor.mention}\nOrganizado por: <@{s['autor']}>\n\n**Terminado em | <t:{agora}:F>**", color=PRETO)
        view_final=ViewSorteio()
        view_final.children[0].label=str(len(s["participantes"]))
        view_final.children[0].emoji="🎉"
        view_final.children[0].style=discord.ButtonStyle.secondary
        await msg.edit(content="🎊 **SORTEIO FINALIZADO** 🎊", embed=embed, view=view_final)
        aviso=await canal.send(f"Você ganhou **{s['premio']}**, {vencedor.mention}!\nResgate seu prêmio no ticket mencionado <#{ID_SUPORTE}>.\nVocê tem 15 minutos para resgatar!\nReroll é automático!")
        evento=asyncio.Event()
        sorteio_pendente[vencedor_id]={"premio":s["premio"], "canal_id":canal.id, "aviso_id":aviso.id, "evento":evento}
        try:
            await asyncio.wait_for(evento.wait(), timeout=900); return
        except asyncio.TimeoutError:
            sorteio_pendente.pop(vencedor_id, None)
            excluidos.append(vencedor_id)
            await canal.send(f"⏰ {vencedor.mention} nao abriu o ticket em 15 minutos, iniciando outro sorteio automatico...")

async def criar_sorteio(premio, segundos, tempo_txt, autor_id, canal_reserva=None):
    canal_sorteio=bot2.get_channel(ID_SORTEIO) or canal_reserva
    if not canal_sorteio: return None
    fim=int((datetime.now(TZ_BR)+timedelta(seconds=segundos)).timestamp())
    embed=discord.Embed(title=f"🎁 Sorteio da {premio}!", description=f"**Clique no 🎁 para participar!**\nOrganizado por: <@{autor_id}>\n\n**Termina em | <t:{fim}:F> (<t:{fim}:R>)**", color=BRANCO)
    msg=await canal_sorteio.send(content=f"<@&{ID_CARGO_MEMBROS}>", embed=embed, view=ViewSorteio(), allowed_mentions=discord.AllowedMentions(roles=True))
    sorteios_ativos[str(msg.id)]={"premio":premio, "qtd_vencedores":1, "participantes":[], "segundos":segundos, "tempo_txt":tempo_txt, "canal_id":canal_sorteio.id, "autor":autor_id, "msg_id":msg.id}
    bot2.loop.create_task(finalizar_sorteio(canal_sorteio, msg.id))
    return canal_sorteio

class ModalCriarSorteio(discord.ui.Modal, title="Criar Sorteio - SD MARKET"):
    premio=discord.ui.TextInput(label="Prêmio", placeholder="Ex: 500 Robux ou SET Pegasus Blade", max_length=100, required=True)
    dias=discord.ui.TextInput(label="Dias (0 se não for)", placeholder="Ex: 1", default="0", max_length=5, required=False)
    horas=discord.ui.TextInput(label="Horas (0 se não for)", placeholder="Ex: 2", default="0", max_length=5, required=False)
    minutos=discord.ui.TextInput(label="Minutos (0 se não for)", placeholder="Ex: 30", default="0", max_length=5, required=False)
    async def on_submit(self, interaction):
        try:
            d=int(self.dias.value or 0); h=int(self.horas.value or 0); m=int(self.minutos.value or 0)
        except:
            await interaction.response.send_message("Coloca só número em dias, horas e minutos!", ephemeral=True); return
        segundos=d*86400+h*3600+m*60
        if segundos<=0:
            await interaction.response.send_message("Coloca pelo menos 1 minuto de sorteio!", ephemeral=True); return
        partes=[]
        if d: partes.append(f"{d} dia(s)")
        if h: partes.append(f"{h} hora(s)")
        if m: partes.append(f"{m} minuto(s)")
        tempo_txt=" e ".join(partes)
        canal_sorteio=await criar_sorteio(self.premio.value, segundos, tempo_txt, interaction.user.id, interaction.channel)
        if not canal_sorteio:
            await interaction.response.send_message("Canal de sorteio não encontrado!", ephemeral=True); return
        await interaction.response.send_message(f"Sorteio criado no {canal_sorteio.mention}! Prêmio: **{self.premio.value}** por **{tempo_txt}**", ephemeral=True)

class ViewPainelSorteio(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="✦ Criar Sorteio", style=discord.ButtonStyle.secondary, custom_id="btn_criar_sorteio2")
    async def criar(self, interaction, button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode criar sorteio!", ephemeral=True); return
        await interaction.response.send_modal(ModalCriarSorteio())

@bot2.command(name="painelsorteio")
async def cmd_painelsorteio(ctx):
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5); return
    embed=discord.Embed(title="✦ SORTEIOS | SAINT D'OR MARKET", description="Selecione uma das opções abaixo:\n\n➤ Participe para concorrer a Robux!\n➤ Fique de olho nos sorteios ativos.\n\n──── ✦\n**Requisitos para participar:**\n➤ Aceitar as regras em #regras\n➤ Estar no servidor durante o sorteio\n\n**Para a equipe:**\n➤ Clique em **Criar Sorteio**\n➤ Preencha o prêmio, dias, horas e minutos\n\n──── ✦\n**SAINT D'OR MARKET**\nSua confiança, nossa prioridade.", color=PRETO)
    await ctx.send(embed=embed, view=ViewPainelSorteio())

@bot2.command(name="sorteio")
async def cmd_sorteio(ctx, tempo: str = None, *, premio: str = None):
    if ctx.author.id!=ID_DONO: return
    if not tempo or not premio:
        await ctx.send("Usa assim: `!sorteio 30s SET Pegasus Blade`", delete_after=5); return
    segundos, tempo_txt=parse_tempo_sorteio(tempo)
    if segundos is None:
        await ctx.send("Tempo inválido! Usa 30s, 10m, 1h ou 1", delete_after=5); return
    try: await ctx.message.delete()
    except: pass
    canal=await criar_sorteio(premio, segundos, tempo_txt, ctx.author.id, ctx.channel)
    if not canal:
        await ctx.send("Canal de sorteio não encontrado!", delete_after=10)

@bot2.command(name="sortear")
async def cmd_sortear(ctx):
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5); return
    await ctx.send("Esse comando nao encerra mais o sorteio na hora, espera o tempo dele acabar!", delete_after=5)

# ---------- CLEAR ----------
@bot2.command(name="clear2")
async def cmd_clear2(ctx, qtd: int = 10):
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5); return
    if qtd > 100: qtd = 100
    await ctx.channel.purge(limit=qtd)
    await ctx.send(f"{qtd} mensagens apagadas!", delete_after=3)

# ---------- SOFTBAN ----------
@bot2.command(name="painelsoftban")
async def cmd_painelsoftban(ctx):
    if ctx.author.id!=ID_DONO: return
    try: await ctx.message.delete()
    except: pass
    embed=discord.Embed(title="✦ SD MARKET • ÁREA ANTISPAM", description="✧ Este canal é monitorado pela nossa equipe de segurança.\n\n✦ Qualquer mensagem enviada aqui resultará em **banimento automático e imediato, sem aviso prévio.**\n\n✧ Canal destinado à identificação de contas de spam e possíveis golpistas.\n\n**✦ SD MARKET | Proteção da comunidade.**", color=0x000000)
    await ctx.send(embed=embed)

# ---------- TERMOS ----------
@bot2.command(name="paineltermos")
async def cmd_paineltermos(ctx):
    if ctx.author.id!=ID_DONO: return
    try: await ctx.message.delete()
    except: pass
    await ctx.send("""# **TERMOS E RESPONSABILIDADES | SD MARKET**

✦ Ao realizar uma compra em nossa loja, o cliente declara estar ciente e de acordo com os seguintes termos e condições:

**01. Pagamento**

A entrega do pedido será iniciada somente após a confirmação do pagamento pela nossa equipe.

**02. Reembolso**

O reembolso será realizado em até 48 horas, exclusivamente em casos de não entrega por responsabilidade da loja, respeitando os direitos previstos em lei.

**03. Prazo de Entrega**

O prazo máximo para entrega é de até 72 horas após a confirmação do pagamento.

**04. Responsabilidades**

A SD MARKET compromete-se a realizar a entrega dentro do prazo estabelecido e oferecer suporte durante o processo. O cliente deverá fornecer informações corretas e conferir todos os dados do pedido antes de efetuar o pagamento.

**05. Cancelamento**

O cancelamento poderá ser solicitado antes do início do processo de entrega. Após a entrega, não serão aceitos cancelamentos por arrependimento, ressalvados os direitos previstos em lei.

**06. Dados do Cliente**

É de inteira responsabilidade do comprador conferir seu nome de usuário (nick) do Roblox e todas as informações fornecidas antes de finalizar a compra.

**07. Atendimento e Tickets**

Tickets que permanecerem sem resposta por mais de 48 horas poderão ser encerrados pela equipe da loja.

**08. Robux Pendente**

Compras realizadas via Gamepass poderão apresentar um período de pendência de 3 a 7 dias, conforme os prazos e as regras estabelecidos pela Roblox.

**09. Limites Diários e Mensais**

Antes de realizar qualquer compra, o cliente deverá verificar atentamente seus limites diários e mensais de recebimento de Robux. Caso o limite seja atingido, o prazo de entrega poderá ser estendido até que o recebimento seja permitido. A loja não se responsabiliza por atrasos decorrentes desses limites.

**10. Segurança e Condições Gerais**

- Menores de idade deverão possuir autorização dos responsáveis legais.
- Tentativas de fraude ou chargeback indevido poderão resultar em banimento.
- A SD MARKET é uma loja independente, sem vínculo oficial com a Roblox Corporation.

──── ✦ ────

**SD MARKET**

*Transparência, segurança e compromisso em cada negociação.*""")

# ---------- CONTAGEM + SOFTBAN + LIMPEZA ----------
@bot2.listen("on_message")
async def tudo_on_message(message):
    if message.author.bot: return
    if message.channel.id==ID_SOFTBAN and not message.author.guild_permissions.administrator:
        try: await message.delete()
        except: pass
        try:
            await message.guild.ban(message.author, reason="Canal anti-spam", delete_message_seconds=604800)
            await message.guild.unban(message.author, reason="Softban")
        except: pass
        return
    if message.channel.id in [ID_VELHA, ID_MOSTRUARIO]:
        try: await message.delete()
        except: pass
        return
    if message.channel.id==ID_CONTAGEM:
        if not message.content.strip().isdigit():
            await message.delete(); return
        numero=int(message.content.strip()); esperado=contagem["numero"]+1
        if numero!=esperado:
            await message.add_reaction("❌")
            await message.channel.send(f"💥 {message.author.mention} errou! Era pra ser **{esperado}**. Voltou pro **0**, próximo é **1**")
            contagem["numero"]=0; contagem["ultimo"]=None; contagem["seguidos"]=0; salvar("contagem.json",contagem); return
        if contagem.get("ultimo")==message.author.id:
            contagem["seguidos"]=contagem.get("seguidos",0)+1
        else:
            contagem["ultimo"]=message.author.id; contagem["seguidos"]=1
        if contagem["seguidos"]>2:
            await message.add_reaction("❌")
            await message.channel.send(f"💥 {message.author.mention} digitou 3 vezes seguidas! Só pode 2. Voltou pro **0**, próximo é **1**")
            contagem["numero"]=0; contagem["ultimo"]=None; contagem["seguidos"]=0; salvar("contagem.json",contagem); return
        contagem["numero"]=numero; salvar("contagem.json",contagem)
        await message.add_reaction("☑️")

# ---------- CALL DO BOT 2 ----------
async def manter_na_call2():
    await bot2.wait_until_ready()
    while True:
        try:
            canal=bot2.get_channel(ID_CALL_FIXA)
            if canal is not None:
                vc=canal.guild.voice_client
                if vc is None:
                    await canal.connect()
                elif vc.channel.id!=ID_CALL_FIXA:
                    await vc.move_to(canal)
        except Exception as e:
            print(f"Erro call bot2: {e}")
        await asyncio.sleep(10)

# ---------- CONVITES + LIGAR BOT 2 ----------
@bot2.listen("on_ready")
async def tudo_on_ready():
    global call2_ligada
    print(f"Bot 2 online: {bot2.user}")
    bot2.add_view(PainelSuporte()); bot2.add_view(FecharSuporte(True)); bot2.add_view(FecharSuporte(False)); bot2.add_view(ViewPainelSorteio()); bot2.add_view(ViewSorteio())
    await bot2.change_presence(activity=discord.CustomActivity(name="Confiança total!", emoji="🤝"))
    if not call2_ligada:
        call2_ligada=True
        bot2.loop.create_task(manter_na_call2())
    for guild in bot2.guilds:
        try: cache_convites[guild.id]={i.code:i.uses for i in await guild.invites()}
        except Exception as e: print("Erro convites:", e)

@bot2.listen("on_member_join")
async def tudo_on_member_join(member):
    canal=bot2.get_channel(ID_INVITES)
    if not canal: return
    antes=cache_convites.get(member.guild.id,{})
    try:
        agora=await member.guild.invites()
        cache_convites[member.guild.id]={i.code:i.uses for i in agora}
        convidante=None
        for i in agora:
            if i.uses>antes.get(i.code,0): convidante=i.inviter; break
        if convidante:
            total=convites_contagem.get(str(convidante.id),0)+1
            convites_contagem[str(convidante.id)]=total; salvar("convites.json",convites_contagem)
            msg=await canal.send(f"👤 {member.mention} chegou pelo convite de **{convidante.display_name}**, que agora tem **{total} convite{'s' if total!=1 else ''}**")
            await msg.add_reaction("🎁")
    except Exception as e: print("Erro convite join:", e)

@bot2.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        if ctx.channel.id in [ID_CONTAGEM, ID_MOSTRUARIO, ID_VELHA]:
            try: await ctx.message.delete()
            except: pass
        return
    print(f"ERRO BOT2 {ctx.command}: {error}")
# ================= FIM BOT 2 =================
async def ligar_bots():
    await asyncio.gather(bot.start(TOKEN), bot2.start(TOKEN2))

asyncio.run(ligar_bots())
