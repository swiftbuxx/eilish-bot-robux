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
BRANCO = 0xFFFFFF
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
ID_COMPRE = 1577758207185522698
ID_CALC = 1577757952398331985
ID_ATENDIMENTO = 1577758128626208869
ID_ATENDENTE = 1577743073264279675
ID_CATEGORIA_PAGAMENTO = 1577759156516167690
ID_CATEGORIA_ENTREGA = 1577759226523160597
ID_AVALIACAO = 1577757991648624700
ID_ENTRADA = 1579246259229696000
ID_DONO = 1268687547026903285
ID_CARGO_AVALIACAO_PENDENTE = 1579283906811797594

LINK_BANNER_ENTRADA = "https://cdn.discordapp.com/attachments/1577758128626208869/1579298368981565480/Cartao_de_luxo_Saint_DOr_em_prata_reluzente_1.png"
LINK_BANNER_CALC = "https://cdn.discordapp.com/attachments/1388009484059672640/1579279870784053278/ROBUX_em_Cromado_Luminoso.png"
CHAVE_PIX_PADRAO = "2bfc7241-5699-438c-9de5-81f3b931171e"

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

info_ticket = {}
codigos_verificacao = {}

class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            com_taxa = TABELA_GAMEPASS.get(q, q * 0.046)
            sem_taxa = TABELA_SEM_TAXA.get(q, q * 0.0359)
            await interaction.response.send_message(f"**Robux por Game Pass**\n{q} Robux\n\n**Sem Taxa:** R${sem_taxa:.2f}\n**Com Taxa:** R${com_taxa:.2f}", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ModalPluss(discord.ui.Modal, title="Robux via Pluss"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            total = TABELA_PLUS.get(q, q * 0.0529)
            await interaction.response.send_message(f"**Robux via Pluss**\n{q} Robux = **R${total:.2f}**", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

# ===== CALCULADORA COM ESTRELINHAS, SEM SWIFT BUXX, SEM EMOJI NOS BOTÕES =====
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
    e1 = discord.Embed(title="CALCULADORA | SD MARKET", description="✦ Olá! Bem-vindo(a) à calculadora da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Consulte os valores e simule a sua compra de forma rápida e segura.\n➤ Escolha uma das opções abaixo para iniciar a simulação.\n\n──── ✦\n**Robux por Game Pass**\n➤ Informe a quantidade desejada e consulte os valores com e sem taxa.\n\n**Robux via Pluss**\n➤ Informe a quantidade desejada e consulte o valor via Pluss.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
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
        await interaction.response.send_message("Regras aceitas! Agora digita `!verificar` para ganhar o cargo de Verificado!", ephemeral=True)

# ===== VERIFICAÇÃO POR CÓDIGO - SEM SITE =====
class ViewVerificacao(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Verificar", style=discord.ButtonStyle.secondary, custom_id="btn_verificar_info")
    async def verificar_info(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"Digita aqui no chat: `!verificar`\n\nVou te mandar um código no seu PV, depois é só digitar `!verificar SEU-CODIGO` que você ganha o cargo de Verificado!", ephemeral=True)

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
    cargo = discord.utils.get(member.guild.roles, name="Membro")
    if cargo and cargo in member.roles:
        try: await member.remove_roles(cargo)
        except: pass
    try:
        canal_entrada = bot.get_channel(ID_ENTRADA)
        if canal_entrada:
            embed = discord.Embed(
                title="Bem-vindo(a) a SD MARKET!",
                description=f"Seja muito bem-vindo(a) à **SD MARKET**, {member.mention}!\n\nÉ um prazer ter você em nossa comunidade! Somos uma loja especializada na venda de **Robux**, sempre buscando oferecer bons preços, segurança e um atendimento de qualidade.\n\nNossa comunidade está aberta a todos, e será um prazer receber cada um de vocês, sejam clientes antigos ou novos membros. Sintam-se à vontade para conhecer nossa loja e aproveitar tudo o que preparamos!\n\n**Para liberar seu acesso ao servidor:**\n\n1. Acesse o canal <#{ID_REGRAS}>.\n2. Leia atentamente as regras.\n3. Clique em **Li e Aceito as Regras** para liberar o acesso aos demais canais.\n\n**Conheça um pouco da nossa loja:**\n\n- <#{ID_COMPRE}>: Nosso espaço para realizar suas compras de Robux.\n- <#{ID_CALC}>: Consulte os valores e faça suas simulações.\n- <#{ID_AVALIACAO}>: Confira as opiniões de nossos clientes.\n\nAgradecemos por fazer parte da **SD MARKET**. Esperamos que tenha uma ótima experiência em nossa comunidade!\n\n**Será sempre um prazer ter você conosco. Boas-vindas à SD MARKET!**",
                color=PRETO)
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_image(url=LINK_BANNER_ENTRADA)
            embed.set_footer(text="SD MARKET - Sua confianca, nossa prioridade!")
            await canal_entrada.send(embed=embed)
    except:
        pass
    try:
        await member.send(f"Olá {member.name}! Bem-vindo(a) à **SD MARKET**!\n\nObrigado por entrar no nosso servidor!\n\nPara começar, vai no canal <#{ID_REGRAS}> e clica em **Li e Aceito as Regras** para liberar todos os canais.\n\nDepois digita `!verificar` para ganhar o cargo de Verificado.\n\nSe quiser comprar Robux, é só abrir um ticket em <#{ID_COMPRE}> e falar com a nossa equipe.\n\nQualquer dúvida, estamos aqui para ajudar!\n\n**SD MARKET - Sua confiança, nossa prioridade!**")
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
    if channel.id in [ID_CATEGORIA_PAGAMENTO, ID_CATEGORIA_ENTREGA, ID_REGRAS, ID_ENTRADA]:
        return
    if channel.name.startswith("ticket-"):
        return
    try:
        await channel.edit(sync_permissions=False)
        await channel.set_permissions(guild.default_role, read_messages=False)
        await channel.set_permissions(cargo_membro, read_messages=True, send_messages=True)
    except:
        pass

sorteios_ativos = {}
def parse_tempo(texto):
    m = re.match(r"(\d+)([smhd])", texto.lower())
    if not m:
        return None
    valor, unidade = int(m.group(1)), m.group(2)
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unidade]
    return valor * mult

class ViewSorteio(discord.ui.View):
    def __init__(self, sorteio_id="0"):
        super().__init__(timeout=None)
        self.sorteio_id = sorteio_id
    @discord.ui.button(label="Participar", style=discord.ButtonStyle.secondary, custom_id="btn_sorteio_participar")
    async def participar(self, interaction: discord.Interaction, button: discord.ui.Button):
        s = sorteios_ativos.get(self.sorteio_id)
        if not s:
            await interaction.response.send_message("Esse sorteio já acabou ou o bot reiniciou!", ephemeral=True)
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
        embed = discord.Embed(title="Sorteio Encerrado!", description=f"**Prêmio:** {s['premio']}\n\nNinguém participou", color=PRETO)
        await msg.edit(embed=embed, view=None)
        await canal.send("Ninguém participou do sorteio")
        return
    vencedores = random.sample(s["participantes"], min(s["qtd_vencedores"], len(s["participantes"])))
    mencoes = " ".join([f"<@{v}>" for v in vencedores])
    embed = discord.Embed(title="Sorteio Encerrado!", description=f"**Prêmio:** {s['premio']}\n\n**Vencedor(es):** {mencoes}\n\nParabéns! Abra um ticket para resgatar!", color=PRETO)
    embed.set_footer(text="SD MARKET - Obrigado por participar!")
    await msg.edit(embed=embed, view=None)
    await canal.send(f"Parabéns {mencoes}! Você ganhou **{s['premio']}**!\nAbra um ticket para resgatar seu prêmio!")

async def mover_para_entrega(channel):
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
    embed = discord.Embed(title="Pagamento Confirmado!", description="Seu pagamento foi confirmado!\n\n**Aguarde que um moderador irá pagar os seus Robux.**\n\nNão se preocupe, já estamos cuidando do seu pedido!\nAssim que for pago, avisamos aqui mesmo no ticket.", color=PRETO)
    embed.set_footer(text="SD MARKET - Entrega em ate 72 horas")
    await channel.send(embed=embed)

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_channels

# ===== VERIFICAÇÃO POR CÓDIGO =====
@bot.command(name="verificar")
async def cmd_verificar(ctx, codigo: str = None):
    if codigo is None:
        novo_codigo = f"SD-{random.randint(1000, 9999)}"
        codigos_verificacao[ctx.author.id] = novo_codigo
        try:
            await ctx.author.send(f"✦ **SD MARKET - Verificação**\n\nSeu código de verificação é:\n**{novo_codigo}**\n\nAgora volta pro servidor e digita:\n`!verificar {novo_codigo}`\n\nDepois disso você ganha o cargo de Verificado!")
            await ctx.send(f"{ctx.author.mention} te mandei o código no seu PV! Olha lá!", delete_after=10)
        except:
            await ctx.send(f"{ctx.author.mention} não consegui mandar PV! Abre seu PV pra eu te mandar o código!", delete_after=10)
        return
    codigo_certo = codigos_verificacao.get(ctx.author.id)
    if codigo_certo is None:
        await ctx.send(f"{ctx.author.mention} primeiro digita só `!verificar` pra eu te mandar o código no PV!", delete_after=10)
        return
    if codigo.upper() != codigo_certo:
        await ctx.send(f"{ctx.author.mention} código errado! Tenta de novo ou digita `!verificar` pra gerar outro.", delete_after=10)
        return
    cargo = ctx.guild.get_role(ID_CARGO_VERIFICADO)
    if cargo:
        await ctx.author.add_roles(cargo)
    cargo_membro = discord.utils.get(ctx.guild.roles, name="Membro")
    if cargo_membro:
        await ctx.author.add_roles(cargo_membro)
    del codigos_verificacao[ctx.author.id]
    await ctx.send(f"✦ Parabéns {ctx.author.mention}! Você foi verificado na SD MARKET! Cargo de Verificado liberado!")

@bot.command(name="clear")
async def cmd_clear(ctx, qtd: int = 10):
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

@bot.command(name="avaliar")
async def cmd_avaliar(ctx, membro: discord.Member = None):
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        await ctx.send("Marca a pessoa! Ex: `!avaliar @pessoa`", delete_after=5)
        return
    cargo = ctx.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
    if not cargo:
        await ctx.send("Cargo Avaliacao Pendente nao encontrado!", delete_after=10)
        return
    await membro.add_roles(cargo)
    embed = discord.Embed(title="Avalie sua compra!", description=f"{membro.mention} sua compra foi finalizada!\n\nAgora você pode avaliar em <#{ID_AVALIACAO}>!\n\nÉ só mandar uma mensagem lá contando como foi o atendimento e a entrega! Quando você avaliar, o cargo sai sozinho.", color=PRETO)
    await ctx.send(embed=embed)
    try:
        await membro.send(f"Opa! Sua compra na SD MARKET foi finalizada!\nAgora você pode avaliar a gente em <#{ID_AVALIACAO}>\nÉ só mandar uma mensagem lá, valeu demais!")
    except:
        pass

@bot.command(name="avaliacao")
async def cmd_avaliacao_alias(ctx, membro: discord.Member = None):
    await cmd_avaliar(ctx, membro)

@bot.command(name="pix")
async def cmd_pix(ctx, membro: discord.Member = None, *, chave_pix=None):
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        await ctx.send("Usa assim: `!pix @pessoa` ou `!pix @pessoa sua-chave-pix`", delete_after=10)
        return
    if chave_pix is None:
        chave_pix = CHAVE_PIX_PADRAO
    embed = discord.Embed(title="Pagamento via PIX - SD MARKET", description=f"{membro.mention} segue a chave PIX para pagamento:\n\n**Chave PIX:**\n`{chave_pix}`\n\nFaz o pagamento e manda o comprovante aqui no ticket!", color=PRETO)
    embed.set_footer(text="SD MARKET - Aguarde a confirmacao do atendente")
    await ctx.send(embed=embed)
    try:
        await membro.send(f"**SD MARKET - Pagamento via PIX**\n\n**Chave:** `{chave_pix}`\n\nFaz o pagamento e manda o comprovante no ticket!")
    except:
        pass

@bot.command(name="sorteio")
async def cmd_sorteio(ctx, tempo: str = None, qtd: int = 1, *, premio: str = None):
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode criar sorteio!", delete_after=5)
        return
    if tempo is None or premio is None:
        await ctx.send("Usa assim: `!sorteio 10m 1 100 Robux`\nEx: `!sorteio 1h 2 Nitro` / `!sorteio 1d 1 1000 Robux`", delete_after=10)
        return
    segundos = parse_tempo(tempo)
    if segundos is None:
        await ctx.send("Tempo invalido! Usa: `10s` `5m` `1h` `1d`", delete_after=5)
        return
    sorteio_id = str(ctx.message.id)
    sorteios_ativos[sorteio_id] = {"premio": premio, "qtd_vencedores": qtd, "participantes": [], "segundos": segundos, "tempo_txt": tempo, "canal_id": ctx.channel.id, "autor": ctx.author.id}
    embed = discord.Embed(title="SORTEIO - SD MARKET", description=f"**Prêmio:** {premio}\n\n**Vencedores:** {qtd}\n**Termina em:** {tempo}\n\nClique no botão **Participar** para entrar!", color=PRETO)
    embed.set_footer(text=f"SD MARKET • 0 participantes • Termina em {tempo}")
    msg = await ctx.send(embed=embed, view=ViewSorteio(sorteio_id))
    sorteios_ativos[sorteio_id]["msg_id"] = msg.id
    bot.loop.create_task(finalizar_sorteio(ctx.channel, msg.id, sorteio_id))
    try: await ctx.message.delete()
    except: pass

@bot.command(name="sortear")
async def cmd_sortear(ctx):
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    for sid, s in list(sorteios_ativos.items()):
        if s["canal_id"] == ctx.channel.id:
            s["segundos"] = 1
            await ctx.send("Sorteando agora...", delete_after=5)
            return
    await ctx.send("Nenhum sorteio ativo aqui!", delete_after=5)

@bot.command(name="reroll")
async def cmd_reroll(ctx):
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    await ctx.send("Usa assim: `!sorteio 1m 1 Premio` pra fazer um novo sorteio rapido!", delete_after=10)

@bot.command(name="pago")
async def cmd_pago(ctx):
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
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    if membro is None or quantidade is None or valor is None:
        await ctx.send("Usa assim: `!entregue @pessoa 1000 46.00 1234`", delete_after=10)
        return
    if pedido_id is None:
        pedido_id = str(ctx.channel.id)[-4:]
    texto_pv = (
        f"**Pedido entregue com sucesso!**\n\n"
        f"Olá {membro.name}, seu pedido foi concluído com sucesso!\n\n"
        f"A **SD MARKET** agradece pela preferência e pela confiança em nossa equipe. Trabalhamos para oferecer um atendimento de qualidade e proporcionar a melhor experiência possível aos nossos clientes.\n\n"
        f"Caso precise de suporte ou tenha alguma dúvida, nossa equipe estará à disposição.\n\n"
        f"**Sua opinião é muito importante para nós!** Se possível, deixe uma avaliação sobre o atendimento recebido e sua experiência com a nossa loja.\n\n"
        f"**Produto entregue**\n{quantidade} Robux\n\n"
        f"**Valor pago**\nR$ {valor}\n\n"
        f"**Número do pedido**\n#{pedido_id}\n\n"
        f"**Avaliação**\nDeixe sua avaliação em <#{ID_AVALIACAO}>\n\n"
        f"Agradecemos novamente por escolher a **SD MARKET**. Esperamos atendê-lo novamente em breve!\n\n"
        f"**Atenciosamente, Equipe SD MARKET.**"
    )
    try:
        await membro.send(texto_pv)
        mandou_pv = True
    except:
        mandou_pv = False
    embed = discord.Embed(title="Pedido entregue com sucesso!", description=f"{membro.mention} seu pedido foi concluído!\n\n**Produto entregue:** {quantidade} Robux\n**Valor pago:** R$ {valor}\n**Número do pedido:** #{pedido_id}\n\nObrigado por comprar na SD MARKET!", color=PRETO)
    embed.set_footer(text="SD MARKET - Deixe sua avaliação!")
    await ctx.send(embed=embed)
    cargo = ctx.guild.get_role(ID_CARGO_AVALIACAO_PENDENTE)
    if cargo:
        try:
            await membro.add_roles(cargo)
            await ctx.send(f"Cargo de avaliação adicionado para {membro.mention}!")
        except:
            pass
    if mandou_pv:
        await ctx.send(f"PV de entrega enviado para {membro.mention}!")
    else:
        await ctx.send(f"Não consegui mandar PV para {membro.mention}, ele está com PV fechado.")

@bot.command(name="entregar")
async def cmd_entregar(ctx, membro: discord.Member = None, quantidade: str = None, valor: str = None, pedido_id: str = None):
    await cmd_entregue(ctx, membro, quantidade, valor, pedido_id)

@bot.command(name="entreguei")
async def cmd_entreguei(ctx, membro: discord.Member = None, quantidade: str = None, valor: str = None, pedido_id: str = None):
    await cmd_entregue(ctx, membro, quantidade, valor, pedido_id)

@bot.command(name="fechar")
async def cmd_fechar(ctx, *, motivo: str = "abriu-fechou"):
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    motivo = motivo.lower()
    if "compr" in motivo:
        status = "COMPROU"
        status_texto = "Cliente comprou"
    elif "nao" in motivo or "não" in motivo or "naocomprou" in motivo:
        status = "NÃO COMPROU"
        status_texto = "Cliente não comprou"
    else:
        status = "ABRIU E FECHOU"
        status_texto = "Cliente abriu e fechou sem comprar"
    dados = info_ticket.get(ctx.channel.id, {})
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
async def cmd_close(ctx, *, motivo: str = "abriu-fechou"):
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
        if canal.id in [ID_REGRAS, ID_ENTRADA]:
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
    await ctx.send("Pronto! Agora quem entrar só vê #regras e #entrada até aceitar!")

class ViewAtendimento(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Assumir Atendimento", style=discord.ButtonStyle.secondary, custom_id="btn_assumir")
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode assumir!", ephemeral=True)
            return
        embed = interaction.message.embeds[0]
        atendente_atual = embed.fields[1].value if len(embed.fields) > 1 else ""
        if atendente_atual != "Aguardando..." and "Aguardando" not in atendente_atual:
            await interaction.response.send_message(f"Esse ticket já foi assumido!", ephemeral=True)
            return
        cliente = embed.fields[0].value if len(embed.fields) > 0 else "N/A"
        ticket = embed.fields[2].value if len(embed.fields) > 2 else "N/A"
        pedido = embed.fields[3].value if len(embed.fields) > 3 else "N/A"
        novo = discord.Embed(title="NOVO TICKET - PAGAMENTO", description="Ticket em atendimento.", color=PRETO)
        novo.add_field(name="Cliente", value=cliente, inline=True)
        novo.add_field(name="Atendente", value=f"{interaction.user.mention}\n{interaction.user.display_name}", inline=True)
        novo.add_field(name="Ticket", value=ticket, inline=True)
        novo.add_field(name="Pedido", value=pedido, inline=False)
        novo.set_footer(text="SD MARKET - Em atendimento")
        view_travada = discord.ui.View(timeout=None)
        btn = discord.ui.Button(label=f"Assumido por {interaction.user.display_name}", style=discord.ButtonStyle.secondary, custom_id="btn_assumir_travado", disabled=True)
        view_travada.add_item(btn)
        await interaction.message.edit(embed=novo, view=view_travada)
        await interaction.response.send_message("Você assumiu o atendimento!", ephemeral=True)

class ViewPainelCompra(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Abrir Ticket", style=discord.ButtonStyle.secondary, custom_id="btn_abrir_ticket")
    async def abrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalTicket())

class ModalTicket(discord.ui.Modal, title="Pedido SD MARKET"):
    nick = discord.ui.TextInput(label="Seu Nick no Roblox", placeholder="Ex: user123", required=True)
    quantidade = discord.ui.TextInput(label="Quantidade", placeholder="Ex: 199 Robux", required=True)
    metodo = discord.ui.TextInput(label="Método", placeholder="Ex: Game pass", required=True)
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
        info_ticket[canal.id] = {"cliente": f"{interaction.user.mention} ({self.nick.value})", "pedido": f"Nick: {self.nick.value} | Qtd: {self.quantidade.value} | Método: {self.metodo.value}"}
        # TICKET SEM BOTÃO - SÓ COMANDOS
        embed_ticket = discord.Embed(title="NOVO PEDIDO | SD MARKET", description=f"✦ Olá {interaction.user.mention}! Obrigado por comprar na SD MARKET.\n\n➤ Aguarde um atendente, já já te atendemos!\n\n──── ✦\n**Comandos da equipe:**\n➤ `!pix @pessoa` - mandar chave PIX\n➤ `!pago` - confirmar pagamento e mover pra entrega\n➤ `!entregue @pessoa 1000 46.00 001` - marcar como entregue\n➤ `!fechar comprou` / `!fechar nao comprou` / `!fechar` - fechar com resumo\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        embed_ticket.add_field(name="Cliente", value=f"{interaction.user.mention}\nNick: {self.nick.value}", inline=True)
        embed_ticket.add_field(name="Pedido", value=f"Nick: {self.nick.value}\nQtd: {self.quantidade.value}\nMétodo: {self.metodo.value}", inline=False)
        await canal.send(embed=embed_ticket)
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_atend = discord.Embed(title="NOVO TICKET | SD MARKET", description=f"✦ Um novo ticket foi criado e está aguardando atendimento.\n\n➤ **Cliente:** {interaction.user.mention}\n➤ **Nick:** {self.nick.value}\n➤ **Atendente:** Aguardando...\n➤ **Ticket:** {canal.mention}\n\n──── ✦\n**Pedido:**\n➤ Nick: {self.nick.value}\n➤ Qtd: {self.quantidade.value}\n➤ Método: {self.metodo.value}\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
            embed_atend.set_footer(text="SD MARKET - Clique em Assumir Atendimento para atender")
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
        e1 = discord.Embed(title="REGRAS OFICIAIS | SD MARKET", description="Seja bem-vindo(a) à **SD MARKET**.\n\nPara garantir um ambiente seguro e organizado, leia as regras abaixo. Ficar no servidor significa que você concorda com elas.", color=PRETO)
        e1.add_field(name="1. Respeito", value="Proibido racismo, homofobia, xenofobia, discurso de ódio ou qualquer desrespeito com outros membros.", inline=False)
        e1.add_field(name="2. Privacidade", value="Proibido divulgar dados pessoais de alguém, como endereço, telefone, documentos ou informações privadas. Pode dar banimento imediato.", inline=False)
        e1.add_field(name="3. Conteúdo Impróprio", value="Proibido conteúdo sexual, pornográfico ou impróprio em qualquer canal, nome ou foto de perfil.", inline=False)
        e1.add_field(name="4. Uso dos Canais", value="Use cada canal para o que ele serve. Proibido spam, flood e mensagens repetidas.", inline=False)
        e1.add_field(name="5. Divulgação", value="Proibido divulgar outras lojas, servidores ou serviços sem autorização da administração.", inline=False)
        e1.add_field(name="6. Compras", value="Toda compra segue os Termos de Compra da loja. Leia tudo antes de pagar.", inline=False)
        e1.add_field(name="7. Regras do Discord", value="Respeite os Termos do Discord. Idade mínima: 13 anos no Brasil.", inline=False)
        e1.add_field(name="8. Punições", value="Quem descumprir pode levar advertência, mute, kick ou ban, dependendo da gravidade.", inline=False)
        e2 = discord.Embed(title="TERMOS DE COMPRA | SD MARKET", description="Ao fazer um pedido, você concorda com as condições abaixo.", color=PRETO)
        e2.add_field(name="1. Pagamento", value="A entrega só começa depois que o pagamento for confirmado pela loja.", inline=False)
        e2.add_field(name="2. Reembolso", value="Reembolso só em caso de não entrega por culpa da loja. Quando devido, em até 48 horas.", inline=False)
        e2.add_field(name="3. Prazo de Entrega", value="Até 72 horas após a confirmação do pagamento.", inline=False)
        e2.add_field(name="4. Depois da Entrega", value="Depois de entregue, o produto é responsabilidade do cliente. Garantia não cobre mau uso.", inline=False)
        e2.add_field(name="5. Menores de Idade", value="Se for menor, precisa ter autorização dos responsáveis para comprar.", inline=False)
        e2.add_field(name="6. Informações Corretas", value="Confira seu nick e dados antes de enviar. Informação errada pode atrasar ou impedir a entrega.", inline=False)
        e2.add_field(name="7. Ticket Abandonado", value="Ticket sem resposta por mais de 48 horas pode ser fechado pela equipe.", inline=False)
        e2.add_field(name="8. Robux Pendente", value="Robux por Gamepass pode ficar pendente na Roblox por 3 a 7 dias. Isso é da Roblox, não é atraso da loja.", inline=False)
        e2.add_field(name="9. Fraude", value="Fraude, chargeback indevido ou má-fé pode dar banimento e bloqueio de atendimento.", inline=False)
        e3 = discord.Embed(title="RESPONSABILIDADES | SD MARKET", description="**Da loja:** Entregar em até 72h, usar seus dados só para o pedido e dar suporte nos tickets.\n\n**Do cliente:** Conferir o pedido antes de pagar, pagar com meio próprio e autorizado, e passar as informações corretas.\n\n**Reembolso e Cancelamento:** Depois de entregue, não tem reembolso por arrependimento. Cancelamento só antes da entrega começar.\n\nA SD MARKET é uma loja independente, sem vínculo oficial com a Roblox Corporation.", color=PRETO)
        e3.set_footer(text="SD MARKET - Transparência, segurança e compromisso em cada negociação.")
        await canal_regras.send(embed=e1)
        await canal_regras.send(embed=e2)
        await canal_regras.send(embed=e3, view=ViewRegras())
        e_ver = discord.Embed(title="VERIFICAÇÃO | SD MARKET", description="✦ Para ganhar o cargo de **Verificado** e liberar tudo:\n\n➤ Digita `!verificar` aqui no chat\n➤ Vou te mandar um código no seu PV\n➤ Depois digita `!verificar SEU-CODIGO` que você ganha o cargo!\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        await canal_regras.send(embed=e_ver, view=ViewVerificacao())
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
        e1 = discord.Embed(title="CALCULADORA | SD MARKET", description="✦ Olá! Bem-vindo(a) à calculadora da SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Consulte os valores e simule a sua compra de forma rápida e segura.\n➤ Escolha uma das opções abaixo para iniciar a simulação.\n\n──── ✦\n**Robux por Game Pass**\n➤ Informe a quantidade desejada e consulte os valores com e sem taxa.\n\n**Robux via Pluss**\n➤ Informe a quantidade desejada e consulte o valor via Pluss.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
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
    bot.add_view(ViewVerificacao())
    bot.add_view(ViewPainelCompra())
    bot.add_view(ViewCalcUnificada())
    bot.add_view(ViewAtendimento())
    bot.add_view(ViewSorteio())

bot.run(TOKEN)
