import discord
from discord.ext import commands
import os
import math
import asyncio
import random
import re
from flask import Flask
from threading import Thread

PRETO = 0x000000
TOKEN = os.getenv("DISCORD_TOKEN")
ID_CARGO_VERIFICADO = 1579848729886990478

app = Flask('')
@app.route('/')
def home():
    return "SD MARKET Bot Online!"
def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
Thread(target=run_flask, daemon=True).start()

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

ID_REGRAS = 1579181913690607709
ID_TERMOS = 1576338560246620181
ID_VERIFICACAO = 1579954212673159200
ID_SORTEIO = 1579952146613407773
ID_PAINEL_SORTEIO = 1579960079166345378
ID_COMPRE = 1577758207185522698
ID_CALC = 1577757952398331985
ID_ATENDIMENTO = 1577758128626208869
ID_ATENDENTE = 1577743073264279675
ID_CATEGORIA_PAGAMENTO = 1577759156516167690
ID_CATEGORIA_ENTREGA = 1577759226523160597
ID_AVALIACAO = 1577757991648624700
ID_ENTRADA = 1579246259229696000
ID_CARGO_AVALIACAO_PENDENTE = 1579283906811797594
LINK_BANNER_ENTRADA = "https://cdn.discordapp.com/attachments/1577758128626208869/1579298368981565480/Cartao_de_luxo_Saint_DOr_em_prata_reluzente_1.png"
LINK_BANNER_CALC = "https://cdn.discordapp.com/attachments/1388009484059672640/1579279870784053278/ROBUX_em_Cromado_Luminoso.png"
LINK_FOTO_REGRAS = "https://cdn.discordapp.com/attachments/1573223104996581477/1579953878454239386/IMG_2364.jpg?ex=6b19b636&is=6b1864b6&hm=986ab0ce74d15e47ef2eca696bdc627eddc93a095f65077d338dfb8c11798fe2"
CHAVE_PIX_PADRAO = "2bfc7241-5699-438c-9de5-81f3b931171e"
QR_CODE_URL = "https://i.imgur.com/QRCODE.png"

EMOJI_TICKET = "<:ticket:1580417366867845321>"
N1 = "<:1saint:1580404538697981952>"
N2 = "<:2saint:1580416314411851867>"
N3 = "<:3saint:1580416367482638386>"
N4 = "<:4saint:1580416422750982255>"
N5 = "<:5saint:1580416529873510542>"
N6 = "<:6saint:1580416572630237274>"
N7 = "<:7saint:1580416614321496064>"
N8 = "<:8saint:1580416657732673628>"
N9 = "<:9saint:1580416696634839150>"

TABELA_GAMEPASS = {100: 5.50, 200: 10.00, 300: 14.50, 400: 19.00, 500: 23.50, 600: 28.00, 700: 32.50, 800: 37.00, 900: 41.50, 1000: 46.00}
TABELA_SEM_TAXA = {100: 4.49, 200: 7.98, 300: 11.47, 400: 14.96, 500: 18.45, 600: 21.94, 700: 25.43, 800: 28.92, 900: 32.41, 1000: 35.90}
TABELA_PLUS = {100: 5.90, 200: 11.90, 300: 16.90, 400: 21.90, 500: 26.90, 600: 30.90, 700: 36.90, 800: 40.90, 900: 45.90, 1000: 52.90}

info_ticket = {}
sorteios_ativos = {}

async def enviar_para_entrega(nick, qtd_robux, valor_pago, usou_desconto, via, link_print, cliente_mention=""):
    canal = bot.get_channel(ID_ATENDIMENTO)
    if not canal:
        return
    desconto_texto = "✅ SIM - Usou desconto" if usou_desconto else "❌ NÃO - Sem desconto"
    via = (via or "").upper().strip()
    if via == "PASS" or "GAME" in via:
        via_texto = "🎟️ Via PASS - Game Pass"
    elif "PLUSS" in via or "PLUS" in via:
        via_texto = "🅿️ Via PLUSS"
    else:
        via_texto = f"❓ Via: {via}"
    embed = discord.Embed(title="📦 Robux Pendente para Entrega", description="✦ Tem um pedido novo pra entregar!", color=PRETO)
    embed.add_field(name="👤 Nick do Cliente", value=f"**{nick}** {cliente_mention}", inline=False)
    embed.add_field(name="🪙 Robux para Entregar", value=f"**{qtd_robux}**", inline=True)
    embed.add_field(name="💰 Valor Pago", value=f"**R$ {valor_pago}**", inline=True)
    embed.add_field(name="🎟️ Método", value=via_texto, inline=False)
    embed.add_field(name="🏷️ Desconto", value=desconto_texto, inline=False)
    embed.add_field(name="🧾 Comprovante / Print", value=f"[Clique aqui para ver o print]({link_print})" if link_print and link_print.startswith("http") else f"{link_print}", inline=False)
    embed.set_footer(text="SD MARKET • Aguardando entrega")
    await canal.send(f"<@&{ID_ATENDENTE}> 🔔 **Tem entrega pendente!**", embed=embed)

# ===== CALCULADORA =====
class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            com_taxa = TABELA_GAMEPASS.get(q, q * 0.046)
            sem_taxa = TABELA_SEM_TAXA.get(q, q * 0.0359)
            embed = discord.Embed(title="CALCULADORA | SD MARKET", description=f"✦ Simulação de compra realizada!\n\n➤ **Quantidade:** {q} Robux\n➤ **Sem Taxa:** R${sem_taxa:.2f}\n➤ **Com Taxa:** R${com_taxa:.2f}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
            embed.set_footer(text="SD MARKET • Game Pass")
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ModalPluss(discord.ui.Modal, title="Robux via Pluss"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            total = TABELA_PLUS.get(q, q * 0.0529)
            embed = discord.Embed(title="CALCULADORA | SD MARKET", description=f"✦ Simulação de compra realizada!\n\n➤ **Quantidade:** {q} Robux\n➤ **Valor:** **R${total:.2f}**\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
            embed.set_footer(text="SD MARKET • Pluss")
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ViewCalcUnificada(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Calcular Game Pass", style=discord.ButtonStyle.secondary, custom_id="btn_gamepass")
    async def btn_gamepass(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalGamePass())
    @discord.ui.button(label="Calcular Pluss", style=discord.ButtonStyle.secondary, custom_id="btn_pluss")
    async def btn_pluss(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalPluss())

@bot.command()
async def calculadora(ctx):
    e1 = discord.Embed(title="CALCULADORA | SD MARKET", description="✦ Olá! Bem-vindo(a) à calculadora da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Consulte os valores e simule a sua compra de forma rápida e segura.\n➤ Escolha uma das opções abaixo para iniciar a simulação.\n\n**Robux por Game Pass**\n➤ Informe a quantidade e consulte os valores com e sem taxa.\n\n**Robux via Pluss**\n➤ Informe a quantidade e consulte o valor via Pluss.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    e1.set_image(url=LINK_BANNER_CALC)
    await ctx.send(embed=e1, view=ViewCalcUnificada())

# ===== REGRAS =====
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
        await interaction.response.send_message("✅ Regras aceitas! Agora vai em #verificação e clica em **Verifique-se** para liberar tudo!", ephemeral=True)

# ===== VERIFICAÇÃO ESTILO ZEND - SÓ LIBERA SE TIVER ACEITADO AS REGRAS =====
class ViewVerificacaoZend(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Verifique-se", style=discord.ButtonStyle.primary, emoji="🔒", custom_id="btn_verifique_se_zend_novo")
    async def verifique_se(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo_verificado = interaction.guild.get_role(ID_CARGO_VERIFICADO)
        cargo_membro = discord.utils.get(interaction.guild.roles, name="Membro")
        if cargo_verificado and cargo_verificado in interaction.user.roles:
            await interaction.response.send_message("Você já está verificado!", ephemeral=True)
            return
        # TRAVA: só libera se já tiver aceitado as regras
        if not cargo_membro or cargo_membro not in interaction.user.roles:
            await interaction.response.send_message("❌ Você precisa aceitar as regras primeiro!\n\nVai em <#" + str(ID_REGRAS) + "> e clica em **Li e Aceito as Regras** antes de se verificar.", ephemeral=True)
            return
        try:
            if cargo_verificado:
                await interaction.user.add_roles(cargo_verificado)
            if cargo_membro:
                await interaction.user.add_roles(cargo_membro)
            await interaction.response.send_message("✅ Você foi verificado com sucesso!\n\n**Cargo atribuído:** Verificado\nAgora você liberou os outros canais: comprar, calculadora, sorteio e tudo!", ephemeral=True)
        except:
            await interaction.response.send_message("Não consegui te dar o cargo, chama um ADM!", ephemeral=True)

@bot.command(name="verificacao")
async def cmd_verificacao(ctx):
    try: await ctx.message.delete()
    except: pass
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Só ADM!", delete_after=5)
        return
    canal = bot.get_channel(ID_VERIFICACAO)
    if not canal:
        await ctx.send("Canal de verificação não encontrado!", delete_after=5)
        return
    async for m in canal.history(limit=20):
        try: await m.delete()
        except: pass
    e_ver = discord.Embed(title="🔒 — autenticação | SD MARKET", description="✦ Realize sua verificação para não perder o acesso e continuar comprando!\n\n➤ Clique no botão **Verifique-se** abaixo\n➤ Você ganha o cargo **Verificado** na hora\n➤ Sem site, sem pedir email, sem pedir nada\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    await canal.send(embed=e_ver, view=ViewVerificacaoZend())
    await ctx.send(f"Painel de verificação enviado para {canal.mention}!", delete_after=5)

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
            await message.add_reaction("⭐")
        except:
            pass
    await bot.process_commands(message)

@bot.event
async def on_member_join(member):
    return

@bot.event
async def on_guild_channel_create(channel):
    guild = channel.guild
    cargo_membro = discord.utils.get(guild.roles, name="Membro")
    cargo_verificado = guild.get_role(ID_CARGO_VERIFICADO)
    if not cargo_membro:
        return
    if isinstance(channel, discord.CategoryChannel):
        if channel.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA]:
            return
        try:
            await channel.set_permissions(guild.default_role, read_messages=False)
            if cargo_verificado:
                await channel.set_permissions(cargo_verificado, read_messages=True)
            await channel.set_permissions(cargo_membro, read_messages=True)
        except:
            pass
        return
    if channel.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA, ID_REGRAS, ID_ENTRADA, ID_VERIFICACAO, ID_TERMOS, ID_SORTEIO, ID_PAINEL_SORTEIO]:
        return
    if channel.name.startswith("ticket-"):
        return
    try:
        await channel.edit(sync_permissions=False)
        await channel.set_permissions(guild.default_role, read_messages=False)
        # Só quem tem Verificado vê os canais normais
        if cargo_verificado:
            await channel.set_permissions(cargo_verificado, read_messages=True, send_messages=True)
        await channel.set_permissions(cargo_membro, read_messages=False)
    except:
        pass

# ===== SORTEIO =====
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
        cargo_verificado = interaction.guild.get_role(ID_CARGO_VERIFICADO)
        if cargo_membro and cargo_membro not in interaction.user.roles:
            await interaction.response.send_message("Você precisa aceitar as regras em #regras para participar!", ephemeral=True)
            return
        if cargo_verificado and cargo_verificado not in interaction.user.roles:
            await interaction.response.send_message("Você precisa se verificar para participar! Vai no canal de verificação.", ephemeral=True)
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
        embed = discord.Embed(title="SORTEIO | SD MARKET", description=f"✦ Novo sorteio na área!\n\n➤ **Prêmio:** {premio}\n➤ **Ganhadores:** {qtd_ganhadores}\n➤ **Termina em:** {tempo_txt}\n\n──── ✦\n**Requisitos para participar:**\n➤ Aceitar as regras\n➤ Estar verificado\n➤ Estar no servidor\n\n──── ✦\nClique no botão **Participar** para entrar!\nClique em **Ver Participantes** para ver quantos já entraram.\n\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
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
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    canal_painel = bot.get_channel(ID_PAINEL_SORTEIO)
    if not canal_painel:
        await ctx.send("Canal do painel não encontrado! Confere o ID_PAINEL_SORTEIO", delete_after=5)
        return
    embed = discord.Embed(title="SORTEIOS | SD MARKET", description="✦ Olá! Bem-vindo(a) aos sorteios da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Participe para concorrer a Robux!\n➤ Fique de olho nos sorteios ativos.\n\n──── ✦\n**Requisitos para participar:**\n➤ Aceitar as regras em #regras\n➤ Estar verificado\n➤ Estar no servidor durante o sorteio\n\n**Para a equipe:**\n➤ Clique em **Criar Sorteio**\n➤ Preencha: Robux, Dias e Ganhadores\n➤ O sorteio vai aparecer automaticamente no canal de sorteio\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    await canal_painel.send(embed=embed, view=ViewPainelSorteio())
    await ctx.send(f"Painel de sorteio enviado para {canal_painel.mention}!", delete_after=5)

@bot.command(name="sortear")
async def cmd_sortear(ctx):
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    for sid, s in list(sorteios_ativos.items()):
        if s["canal_id"] == ID_SORTEIO:
            s["segundos"] = 1
            await ctx.send("Sorteando agora...", delete_after=5)
            return
    await ctx.send("Nenhum sorteio ativo!", delete_after=5)

# ===== FUNÇÕES TICKET =====
async def mover_para_entrega(channel):
    if channel.id in info_ticket:
        info_ticket[channel.id]["status"] = "COMPROU"
        info_ticket[channel.id]["status_texto"] = "Cliente comprou"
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
    embed = discord.Embed(title="PAGAMENTO CONFIRMADO | SD MARKET", description="✦ Pagamento confirmado com sucesso!\n\n➤ Aguarde que um moderador irá pagar os seus Robux.\n➤ Não se preocupe, já estamos cuidando do seu pedido!\n➤ Assim que for pago, avisamos aqui mesmo no ticket.\n\n──── ✦\n**Prazo de entrega:** até 72 horas\n\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    embed.set_footer(text="SD MARKET • Pagamento Confirmado")
    await channel.send(embed=embed)
    dados = info_ticket.get(channel.id, {})
    if dados:
        await enviar_para_entrega(
            nick=dados.get("nick", "Não informado"),
            qtd_robux=dados.get("quantidade", "Não informado"),
            valor_pago=dados.get("valor", "A confirmar"),
            usou_desconto=dados.get("desconto", False),
            via=dados.get("metodo", "Não informado"),
            link_print=dados.get("print_link", "Sem print - confirmar no ticket"),
            cliente_mention=dados.get("cliente_mention", "")
        )

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_channels

@bot.command(name="clear")
async def cmd_clear(ctx, qtd: int = 10):
    try: await ctx.message.delete()
    except: pass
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

@bot.command(name="pix")
async def cmd_pix(ctx, membro: discord.Member = None, *, chave_pix=None):
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        await ctx.send("Usa assim: `!pix @pessoa`", delete_after=10)
        return
    if chave_pix is None:
        chave_pix = CHAVE_PIX_PADRAO
    embed = discord.Embed(title="PAGAMENTO VIA PIX | SD MARKET", description=f"✦ Olá {membro.mention}!\n\n➤ Segue os dados para pagamento via PIX:\n\n**Nome:**\nMarcos Vinicio\n\n**Banco:**\nMercado Pago\n\n**Chave PIX:**\n`{chave_pix}`\n\n➤ Faz o pagamento e manda o comprovante aqui no ticket!\n➤ Depois de pagar, aguarde a confirmação de um atendente.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    embed.set_footer(text="SD MARKET • Aguarde a confirmação do atendente")
    await ctx.send(embed=embed)

@bot.command(name="pago")
async def cmd_pago(ctx):
    try: await ctx.message.delete()
    except: pass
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
    try: await ctx.message.delete()
    except: pass
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        await ctx.send("Marca a pessoa! Usa assim: `!entregue @pessoa`", delete_after=10)
        return
    if ctx.channel.id in info_ticket:
        info_ticket[ctx.channel.id]["status"] = "COMPROU"
        info_ticket[ctx.channel.id]["status_texto"] = "Cliente comprou"
    if pedido_id is None:
        pedido_id = str(ctx.channel.id)[-4:]
    if quantidade and valor:
        detalhe_pv = f"Seu pedido de **{quantidade} Robux** foi entregue com sucesso.\n\n**Valor:** R$ {valor}\n**Pedido:** #{pedido_id}"
        detalhe_ticket = f"**Produto entregue:** {quantidade} Robux\n**Valor pago:** R$ {valor}\n**Número do pedido:** #{pedido_id}"
    elif quantidade:
        detalhe_pv = f"Seu pedido de **{quantidade} Robux** foi entregue com sucesso.\n\n**Pedido:** #{pedido_id}"
        detalhe_ticket = f"**Produto entregue:** {quantidade} Robux\n**Número do pedido:** #{pedido_id}"
    else:
        detalhe_pv = f"Seu pedido foi entregue com sucesso."
        detalhe_ticket = f"**Número do pedido:** #{pedido_id}"
    texto_pv = f"**PEDIDO ENTREGUE | SD MARKET**\n\n✦ Olá, **{membro.name}**,\n\n➤ {detalhe_pv}\n\n──── ✦\nAgradecemos pela preferência e pela confiança.\n\nSe possível, deixe sua avaliação em <#{ID_AVALIACAO}>. Sua opinião é muito importante para nós.\n\nSD MARKET\nSua confiança, nossa prioridade."
    try:
        await membro.send(texto_pv)
    except:
        pass
    embed = discord.Embed(title="PEDIDO ENTREGUE | SD MARKET", description=f"✦ {membro.mention} seu pedido foi concluído!\n\n➤ {detalhe_ticket}\n\n──── ✦\nObrigado por comprar na SD MARKET!\n\nSe puder, deixe sua avaliação em <#{ID_AVALIACAO}>\n\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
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
    try: await ctx.message.delete()
    except: pass
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    dados = info_ticket.get(ctx.channel.id, {})
    categoria = ctx.channel.category.name.lower() if ctx.channel.category else ""
    if motivo is None:
        if dados.get("status") == "COMPROU" or "entrega" in categoria:
            status, status_texto = "COMPROU", "Cliente comprou"
        else:
            status, status_texto = "ABRIU E FECHOU", "Cliente abriu e fechou sem comprar"
    else:
        motivo = motivo.lower()
        if "compr" in motivo and "nao" not in motivo and "não" not in motivo:
            status, status_texto = "COMPROU", "Cliente comprou"
        elif "nao" in motivo or "não" in motivo or "naocomprou" in motivo:
            status, status_texto = "NÃO COMPROU", "Cliente não comprou"
        else:
            status, status_texto = "ABRIU E FECHOU", "Cliente abriu e fechou sem comprar"
    if status != "COMPROU":
        cliente = dados.get("cliente", "Não registrado")
        pedido = dados.get("pedido", "Não registrado")
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_resumo = discord.Embed(title="RESUMO DO TICKET | SD MARKET", description=f"✦ Ticket finalizado!\n\n➤ **Cliente:** {cliente}\n➤ **Pedido:** {pedido}\n➤ **Status:** {status_texto}\n➤ **Fechado por:** {ctx.author.mention}\n➤ **Canal:** {ctx.channel.name}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
            embed_resumo.set_footer(text=f"SD MARKET • Status: {status}")
            await canal_atend.send(embed=embed_resumo)
    await ctx.send(f"Ticket será fechado em 5 segundos... Status: **{status}**")
    await asyncio.sleep(5)
    try: await ctx.channel.delete()
    except: pass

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
    cargo_verificado = guild.get_role(ID_CARGO_VERIFICADO)
    # Canais que todo mundo vê mesmo sem verificar
    canais_livres = [ID_REGRAS, ID_ENTRADA, ID_VERIFICACAO, ID_TERMOS, ID_SORTEIO]
    for categoria in guild.categories:
        if categoria.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA]:
            continue
        try:
            await categoria.set_permissions(guild.default_role, read_messages=False)
            if cargo_verificado:
                await categoria.set_permissions(cargo_verificado, read_messages=True)
            await categoria.set_permissions(cargo_membro, read_messages=False)
        except:
            pass
    for canal in guild.channels:
        if canal.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA]:
            continue
        if canal.id in canais_livres:
            try:
                await canal.set_permissions(guild.default_role, read_messages=True, send_messages=False)
                if cargo_verificado:
                    await canal.set_permissions(cargo_verificado, read_messages=True, send_messages=False)
                await canal.set_permissions(cargo_membro, read_messages=True, send_messages=False)
            except:
                pass
            continue
        try:
            if isinstance(canal, discord.TextChannel):
                await canal.edit(sync_permissions=False)
            await canal.set_permissions(guild.default_role, read_messages=False)
            if cargo_verificado:
                await canal.set_permissions(cargo_verificado, read_messages=True, send_messages=True)
            await canal.set_permissions(cargo_membro, read_messages=False)
        except:
            pass
    await ctx.send("Pronto! Agora quem não verificou só vê #regras e #verificação!")

class ViewAtendimento(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Assumir Atendimento", style=discord.ButtonStyle.secondary, custom_id="btn_assumir")
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode assumir!", ephemeral=True)
            return
        embed = interaction.message.embeds[0]
        if "Aguardando" not in embed.description:
            await interaction.response.send_message(f"Esse ticket já foi assumido!", ephemeral=True)
            return
        desc = embed.description
        cliente_linha = [l for l in desc.split("\n") if "Cliente:" in l]
        cliente = cliente_linha[0].replace("➤ **Cliente:**", "").strip() if cliente_linha else "N/A"
        ticket_linha = [l for l in desc.split("\n") if "Ticket:" in l]
        ticket = ticket_linha[0].replace("➤ **Ticket:**", "").strip() if ticket_linha else "N/A"
        pedido = desc.split("**Pedido:**")[-1].replace("──── ✦", "").replace("SD MARKET", "").replace("Sua confiança, nossa prioridade.", "").strip()
        novo = discord.Embed(title="TICKET EM ATENDIMENTO | SD MARKET", description=f"✦ Ticket em atendimento.\n\n➤ **Cliente:** {cliente}\n➤ **Atendente:** {interaction.user.mention}\n➤ **Ticket:** {ticket}\n\n──── ✦\n**Pedido:**\n{pedido}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        novo.set_footer(text="SD MARKET • Em atendimento")
        view_travada = discord.ui.View(timeout=None)
        btn = discord.ui.Button(label=f"Assumido por {interaction.user.display_name}", style=discord.ButtonStyle.secondary, custom_id="btn_assumir_travado", disabled=True)
        view_travada.add_item(btn)
        await interaction.message.edit(embed=novo, view=view_travada)
        await interaction.response.send_message("Você assumiu o atendimento!", ephemeral=True)

class ViewPainelCompra(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Abrir Ticket", style=discord.ButtonStyle.secondary, emoji=EMOJI_TICKET, custom_id="btn_abrir_ticket")
    async def abrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalTicket())

class ModalTicket(discord.ui.Modal, title="Pedido SD MARKET"):
    nick = discord.ui.TextInput(label="Seu Nick no Roblox", placeholder="Ex: user123", required=True)
    quantidade = discord.ui.TextInput(label="Quantidade", placeholder="Ex: 199 Robux", required=True)
    metodo = discord.ui.TextInput(label="Método - Pass ou Pluss?", placeholder="Ex: Game pass ou Pluss", required=True)
    desconto = discord.ui.TextInput(label="Usou desconto? SIM ou NÃO", placeholder="SIM ou NÃO", required=False, max_length=3)
    valor = discord.ui.TextInput(label="Valor que vai pagar R$", placeholder="Ex: 10.00", required=False, max_length=10)
    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        categoria_pag = bot.get_channel(ID_CATEGORIA_PAGAMENTO)
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=False), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        cargo_atendente = guild.get_role(ID_ATENDENTE)
        if cargo_atendente:
            overwrites[cargo_atendente] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        nome_canal = self.nick.value.lower().replace(" ", "-").replace("_", "-")
        nome_canal = "".join(c for c in nome_canal if c.isalnum() or c == "-")
        if not nome_canal:
            nome_canal = interaction.user.name
        canal = await guild.create_text_channel(f"ticket-{nome_canal}", category=categoria_pag, overwrites=overwrites)
        usou_desconto = (self.desconto.value or "").upper().strip() == "SIM"
        info_ticket[canal.id] = {
            "cliente": f"{interaction.user.mention} ({self.nick.value})",
            "cliente_mention": interaction.user.mention,
            "nick": self.nick.value,
            "quantidade": self.quantidade.value,
            "metodo": self.metodo.value,
            "desconto": usou_desconto,
            "valor": self.valor.value or "A confirmar",
            "print_link": "Sem print - confirmar no ticket",
            "pedido": f"Nick: {self.nick.value} | Qtd: {self.quantidade.value} | Método: {self.metodo.value} | Desconto: {'SIM' if usou_desconto else 'NÃO'} | Valor: R$ {self.valor.value or 'A confirmar'}"
        }
        embed_ticket = discord.Embed(title="NOVO PEDIDO | SD MARKET", description=f"✦ Olá {interaction.user.mention}! Obrigado por comprar na SD MARKET.\n\n➤ Aguarde um atendente, já já te atendemos!\n\n──── ✦\n**Cliente:** {interaction.user.mention}\n**Nick:** {self.nick.value}\n\n**Pedido:**\n➤ Nick: {self.nick.value}\n➤ Qtd: {self.quantidade.value}\n➤ Método: {self.metodo.value}\n➤ Desconto: {'SIM' if usou_desconto else 'NÃO'}\n➤ Valor: R$ {self.valor.value or 'A confirmar'}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed_ticket.set_footer(text="SD MARKET • Aguarde um atendente")
        await canal.send(embed=embed_ticket)
        embed_pix = discord.Embed(title="PAGAMENTO VIA PIX | SD MARKET", description=f"✦ Olá {interaction.user.mention}!\n\n➤ Segue os dados para pagamento via PIX:\n\n**Nome:**\nMarcos Vinicio\n\n**Banco:**\nMercado Pago\n\n**Chave PIX:**\n`{CHAVE_PIX_PADRAO}`\n\n➤ Faz o pagamento e clica em **Já paguei** aqui embaixo!\n➤ Depois de pagar, aguarde a confirmação de um atendente.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed_pix.set_image(url=QR_CODE_URL)
        embed_pix.set_footer(text="SD MARKET • Aguarde a confirmação do atendente")

        class ViewJaPaguei(discord.ui.View):
            def __init__(self):
                super().__init__(timeout=None)
            @discord.ui.button(label="✅ Já paguei", style=discord.ButtonStyle.success, custom_id="btn_ja_paguei")
            async def ja_paguei(self, interaction2: discord.Interaction, button: discord.ui.Button):
                await interaction2.response.send_message("✅ Recebemos seu aviso! Estamos confirmando seu pagamento, aguarde...", ephemeral=True)
                await canal.send(f"⏳ {interaction2.user.mention} clicou em **Já paguei**. <@&{ID_ATENDENTE}> confirma o pagamento com `!pago` para liberar a entrega.")

        await canal.send(embed=embed_pix, view=ViewJaPaguei())
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_atend = discord.Embed(title="NOVO TICKET | SD MARKET", description=f"✦ Um novo ticket foi criado e está aguardando atendimento.\n\n➤ **Cliente:** {interaction.user.mention}\n➤ **Nick:** {self.nick.value}\n➤ **Atendente:** Aguardando...\n➤ **Ticket:** {canal.mention}\n\n──── ✦\n**Pedido:**\n➤ Nick: {self.nick.value}\n➤ Qtd: {self.quantidade.value}\n➤ Método: {self.metodo.value}\n➤ Desconto: {'SIM' if usou_desconto else 'NÃO'}\n➤ Valor: R$ {self.valor.value or 'A confirmar'}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
            embed_atend.set_footer(text="SD MARKET • Clique em Assumir Atendimento para atender")
            await canal_atend.send(embed=embed_atend, view=ViewAtendimento())
        await interaction.response.send_message(f"Ticket criado! Vá para {canal.mention}", ephemeral=True)

@bot.event
async def on_command_error(ctx, error):
    print(f"ERRO NO COMANDO {ctx.command}: {error}")

@bot.command(name="teste")
async def cmd_teste(ctx):
    await ctx.send(f"Bot tá funcionando! Oi {ctx.author.mention}")

@bot.command()
async def setup(ctx):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Você não tem permissão!", delete_after=5)
        return
    await ctx.send("Enviando painéis... Aguarde!")
    canal_regras = bot.get_channel(ID_REGRAS)
    if canal_regras:
        async for m in canal_regras.history(limit=50):
            try: await m.delete()
            except: pass
        e1 = discord.Embed(title="✦ REGRAS OFICIAIS | SD MARKET", description=f"Seja muito bem-vindo(a) à **SD MARKET**!\n\nPara garantir um ambiente seguro, respeitoso e organizado, estabelecemos algumas diretrizes que devem ser respeitadas por todos os membros. A permanência em nosso servidor representa a concordância com as regras descritas abaixo.\n\n────── ✦ ──────\n\n**{N1} 01. Respeito e Convivência**\n\nTodos os membros devem manter uma postura respeitosa e cordial dentro do servidor. Não serão tolerados comportamentos ofensivos, discriminação, racismo, homofobia, xenofobia, ameaças, provocações ou qualquer manifestação de preconceito e discurso de ódio.\n\n**{N2} 02. Privacidade e Segurança**\n\nA privacidade de todos deve ser respeitada. É expressamente proibido divulgar, compartilhar ou expor informações pessoais de terceiros sem autorização. Qualquer tentativa de vazamento de dados, exposição ou violação de privacidade poderá resultar em banimento imediato.\n\n**{N3} 03. Conteúdo Impróprio**\n\nNão será permitido o envio ou compartilhamento de conteúdos sexuais, explícitos, violentos ou inadequados. Essa restrição se aplica a mensagens, imagens, vídeos, nomes de usuário, apelidos e fotos de perfil, independentemente do canal utilizado.\n\n**{N4} 04. Organização dos Canais**\n\nCada canal possui uma finalidade específica e deve ser utilizado corretamente. Não serão permitidos spam, flood, mensagens repetitivas ou qualquer comportamento que prejudique a organização do servidor. Dúvidas, solicitações e assuntos relacionados às compras devem ser direcionados aos canais apropriados.\n\n**{N5} 05. Divulgação e Publicidade**\n\nÉ proibida a divulgação de lojas, servidores, comunidades, produtos ou serviços externos sem autorização prévia da administração. O compartilhamento de convites, propagandas ou mensagens promocionais não autorizadas poderá resultar na remoção do conteúdo e na aplicação de penalidades.\n\n**{N6} 06. Compras e Responsabilidades**\n\nTodas as compras realizadas na SD MARKET estão sujeitas aos Termos de Compra estabelecidos pela loja. É responsabilidade do cliente ler e compreender as condições antes de realizar qualquer pagamento. Para evitar problemas, todas as negociações devem ocorrer pelos canais oficiais da loja. Em caso de dúvidas, atrasos ou dificuldades relacionadas a um pedido, o cliente deverá entrar em contato com a equipe por meio do suporte oficial.\n\n**{N7} 07. Conduta com a Equipe**\n\nTodos os membros devem respeitar os administradores, moderadores e demais integrantes da equipe. Orientações da administração devem ser seguidas, e qualquer problema deverá ser comunicado de maneira educada e pelos canais adequados. É proibido se passar por integrantes da equipe ou utilizar indevidamente seus nomes e cargos.\n\n**{N8} 08. Diretrizes do Discord**\n\nTodos os participantes devem cumprir os Termos de Serviço e as Diretrizes da Comunidade do Discord. A idade mínima exigida para utilizar a plataforma no Brasil é de 13 anos, respeitadas as demais exigências aplicáveis.\n\n**{N9} 09. Penalidades e Medidas Disciplinares**\n\nO descumprimento de qualquer regra poderá resultar em advertência, silenciamento temporário (mute), expulsão do servidor (kick) ou banimento. A penalidade será determinada pela administração de acordo com a gravidade da infração, podendo casos mais sérios resultar em banimento imediato, sem necessidade de aviso prévio.\n\n────── ✦ ──────\n\n**CONSIDERAÇÕES FINAIS**\n\nA administração da SD MARKET reserva-se o direito de analisar situações não previstas nestas regras e aplicar as medidas necessárias para preservar a segurança, a organização e o bom funcionamento da comunidade.\n\nAs regras poderão ser atualizadas a qualquer momento, sendo responsabilidade de cada membro acompanhar possíveis alterações.\n\n**SD MARKET**\n*Sua confiança, nossa prioridade.*", color=PRETO)
        e1.set_image(url=LINK_FOTO_REGRAS)
        await canal_regras.send(embed=e1, view=ViewRegras())
    canal_termos = bot.get_channel(ID_TERMOS)
    if canal_termos:
        async for m in canal_termos.history(limit=20):
            try: await m.delete()
            except: pass
        e2 = discord.Embed(title="TERMOS DE COMPRA | SD MARKET", description="✦ Ao fazer um pedido, você concorda com as condições abaixo.\n\n➤ **1. Pagamento:** A entrega só começa depois que o pagamento for confirmado.\n➤ **2. Reembolso:** Só em caso de não entrega por culpa da loja. Em até 48h.\n➤ **3. Prazo de Entrega:** Até 72 horas após a confirmação.\n➤ **4. Depois da Entrega:** Depois de entregue, o produto é responsabilidade do cliente.\n➤ **5. Menores de Idade:** Se for menor, precisa ter autorização dos responsáveis.\n➤ **6. Informações Corretas:** Confira seu nick antes de enviar.\n➤ **7. Ticket Abandonado:** Ticket sem resposta por 48h pode ser fechado.\n➤ **8. Robux Pendente:** Robux por Gamepass pode ficar pendente 3 a 7 dias na Roblox.\n➤ **9. Fraude:** Fraude ou chargeback pode dar banimento.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        e3 = discord.Embed(title="RESPONSABILIDADES | SD MARKET", description="✦ Responsabilidades da loja e do cliente.\n\n➤ **Da loja:** Entregar em até 72h e dar suporte nos tickets.\n➤ **Do cliente:** Conferir o pedido antes de pagar e passar as infos corretas.\n\n**Reembolso e Cancelamento:**\n➤ Depois de entregue, não tem reembolso por arrependimento.\n➤ Cancelamento só antes da entrega começar.\n\nA SD MARKET é uma loja independente, sem vínculo oficial com a Roblox Corporation.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        e3.set_footer(text="SD MARKET - Transparência, segurança e compromisso em cada negociação.")
        await canal_termos.send(embed=e2)
        await canal_termos.send(embed=e3)
    canal_verificacao = bot.get_channel(ID_VERIFICACAO)
    if canal_verificacao:
        async for m in canal_verificacao.history(limit=20):
            try: await m.delete()
            except: pass
        e_ver = discord.Embed(title="🔒 — autenticação | SD MARKET", description="✦ Realize sua verificação para não perder o acesso e continuar comprando!\n\n➤ Clique no botão **Verifique-se** abaixo\n➤ Você ganha o cargo **Verificado** na hora\n➤ Sem site, sem pedir email, sem pedir nada\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        await canal_verificacao.send(embed=e_ver, view=ViewVerificacaoZend())
    canal_compre = bot.get_channel(ID_COMPRE)
    if canal_compre:
        async for m in canal_compre.history(limit=20):
            try: await m.delete()
            except: pass
        embed_ticket = discord.Embed(title="COMPRAR | SD MARKET", description="✦ Olá! Bem-vindo(a) à SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Agradecemos pela preferência e pela confiança em nossa loja.\n➤ Deseja comprar Robux? É simples! Clique no botão abaixo e abra um ticket para realizar seu pedido.\n➤ Nossa equipe estará disponível para atender você e esclarecer suas dúvidas.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        await canal_compre.send(embed=embed_ticket, view=ViewPainelCompra())
    canal_calc = bot.get_channel(ID_CALC)
    if canal_calc:
        async for m in canal_calc.history(limit=20):
            try: await m.delete()
            except: pass
        e1 = discord.Embed(title="CALCULADORA | SD MARKET", description="✦ Olá! Bem-vindo(a) à calculadora da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Consulte os valores e simule a sua compra de forma rápida e segura.\n➤ Escolha uma das opções abaixo para iniciar a simulação.\n\n**Robux por Game Pass**\n➤ Informe a quantidade e consulte os valores com e sem taxa.\n\n**Robux via Pluss**\n➤ Informe a quantidade e consulte o valor via Pluss.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        e1.set_image(url=LINK_BANNER_CALC)
        await canal_calc.send(embed=e1, view=ViewCalcUnificada())
    canal_av = bot.get_channel(ID_AVALIACAO)
    if canal_av:
        async for m in canal_av.history(limit=20):
            try:
                if m.author == bot.user:
                    await m.delete()
            except: pass
    await ctx.send("Pronto!")

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(ViewRegras())
    bot.add_view(ViewVerificacaoZend())
    bot.add_view(ViewPainelCompra())
    bot.add_view(ViewCalcUnificada())
    bot.add_view(ViewAtendimento())
    bot.add_view(ViewSorteio())
    bot.add_view(ViewPainelSorteio())

bot.run(TOKEN)
