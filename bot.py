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

LINK_BANNER_ENTRADA = "https://cdn.discordapp.com/attachments/1577758128626208869/1579298368981565480/Cartao_de_luxo_Saint_DOr_em_prata_reluzente_1.png?ex=6b1753b9&is=6b160239&hm=114af309fcde970af7a66e2307cc3c51dacadc47b737a85fc256c6cb27395a2d"
LINK_BANNER_CALC = "https://cdn.discordapp.com/attachments/1388009484059672640/1579279870784053278/ROBUX_em_Cromado_Luminoso.png?ex=6b17427e&is=6b15f0fe&hm=eb687b28c2032069067d93482ed31e3cb663b6b640bff8d2f9031f089c84fce9&"
CHAVE_PIX_PADRAO = "SUA-CHAVE-PIX-AQUI"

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

class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            com_taxa = TABELA_GAMEPASS.get(q, q * 0.046)
            sem_taxa = TABELA_SEM_TAXA.get(q, q * 0.0359)
            await interaction.response.send_message(f"🎫 **Robux por Game Pass**\n{q} Robux\n\n✅ **Sem Taxa:** R${sem_taxa:.2f}\n🎫 **Com Taxa:** R${com_taxa:.2f}", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ModalPluss(discord.ui.Modal, title="Robux via Pluss"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            total = TABELA_PLUS.get(q, q * 0.0529)
            await interaction.response.send_message(f"💠 **Robux via Pluss**\n{q} Robux = **R${total:.2f}**", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ViewCalcGamePass(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="⠀⠀⠀⠀Calcular⠀⠀⠀⠀", style=discord.ButtonStyle.secondary, custom_id="btn_gamepass")
    async def btn_gamepass(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalGamePass())

class ViewCalcPluss(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="⠀⠀⠀⠀Calcular⠀⠀⠀⠀", style=discord.ButtonStyle.secondary, custom_id="btn_pluss")
    async def btn_pluss(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalPluss())

@bot.command()
async def calculadora(ctx):
    e1 = discord.Embed(title="☀️ Calculadora de Robux", description="Consulte os valores e simule a sua compra de forma rápida e segura.", color=PRETO)
    e1.add_field(name="☀️ Robux por Game Pass", value="Informe a quantidade de Robux desejada e consulte os valores com e sem taxa.", inline=False)
    e1.set_image(url=LINK_BANNER_CALC)
    await ctx.send(embed=e1, view=ViewCalcGamePass())
    e2 = discord.Embed(title="☀️ Robux via Pluss", description="Informe a quantidade de Robux desejada e consulte o valor via Pluss.\n\nEquipe Swift Buxx | Selecione uma das opções abaixo para iniciar a simulação", color=PRETO)
    await ctx.send(embed=e2, view=ViewCalcPluss())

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
        await interaction.response.send_message("✅ Regras aceitas! Bem-vindo(a) à SD MARKET! Todos os canais foram liberados pra você!", ephemeral=True)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.channel.id == ID_AVALIACAO:
        try:
            await message.add_reaction("⭐")
            await message.add_reaction("🌟")
            await message.add_reaction("✨")
            await message.add_reaction("💫")
            await message.add_reaction("🤍")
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
            embed = discord.Embed(title="Bem-vindo(a) a SD MARKET!", description=f"Ola {member.mention}, que bom ter voce aqui!\n\nA SD MARKET e a sua loja de Robux com atendimento rapido, seguro e com preco justo.\n\n**Pra liberar tudo, faz assim:**\n1. Vai em <#{ID_REGRAS}>\n2. Le rapidinho e clica em **Li e Aceito as Regras**\n3. Pronto! Vai liberar todos os canais!\n\n**O que voce encontra aqui:**\n- Comprar Robux em <#{ID_COMPRE}> - E so abrir um ticket, falar seu nick, a quantidade e o metodo\n- Simular o valor em <#{ID_CALC}> - Ve quanto custa com taxa, sem taxa e via Pluss\n- Ver avaliacoes de quem ja comprou em <#{ID_AVALIACAO}>\n\n**Antes de comprar, leia:**\n- Confira seu nick do Roblox antes de enviar\n- Pagamento so depois que o atendente confirmar no ticket\n- Entrega em ate 72 horas apos a confirmacao do pagamento\n- Guarde o comprovante ate receber seu Robux\n\nQualquer duvida, abre um ticket que a gente te ajuda!\nObrigado por escolher a SD MARKET!", color=PRETO)
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_image(url=LINK_BANNER_ENTRADA)
            embed.set_footer(text="SD MARKET - Sua confianca, nossa prioridade!")
            await canal_entrada.send(embed=embed)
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
    @discord.ui.button(label="🎉 Participar", style=discord.ButtonStyle.secondary, custom_id="btn_sorteio_participar")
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
            await interaction.response.send_message("Você entrou no sorteio! Boa sorte! 🎉", ephemeral=True)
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
        embed = discord.Embed(title="🎉 Sorteio Encerrado!", description=f"**Prêmio:** {s['premio']}\n\nNinguém participou 😢", color=PRETO)
        await msg.edit(embed=embed, view=None)
        await canal.send("Ninguém participou do sorteio 😢")
        return
    vencedores = random.sample(s["participantes"], min(s["qtd_vencedores"], len(s["participantes"])))
    mencoes = " ".join([f"<@{v}>" for v in vencedores])
    embed = discord.Embed(title="🎉 Sorteio Encerrado!", description=f"**Prêmio:** {s['premio']}\n\n**Vencedor(es):** {mencoes}\n\nParabéns! Abra um ticket para resgatar!", color=PRETO)
    embed.set_footer(text="SD MARKET - Obrigado por participar!")
    await msg.edit(embed=embed, view=None)
    await canal.send(f"🎉 Parabéns {mencoes}! Você ganhou **{s['premio']}**!\nAbra um ticket para resgatar seu prêmio!")

class ViewTicketControles(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Confirmar Pagamento", style=discord.ButtonStyle.secondary, custom_id="btn_ticket_pago", emoji="✅")
    async def btn_pago(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode confirmar!", ephemeral=True)
            return
        categoria_entrega = bot.get_channel(ID_CATEGORIA_ENTREGA)
        if categoria_entrega:
            await interaction.channel.edit(category=categoria_entrega)
        try:
            await interaction.channel.purge(limit=100)
        except:
            pass
        embed = discord.Embed(title="Pagamento Confirmado!", description="Seu pagamento foi confirmado!\n\n**Aguarde que um moderador ira pagar os seus Robux.**\n\nNao se preocupe, ja estamos cuidando do seu pedido!\nAssim que for pago, avisamos aqui mesmo no ticket.", color=PRETO)
        embed.set_footer(text="SD MARKET - Entrega em ate 72 horas")
        await interaction.channel.send(embed=embed)
    @discord.ui.button(label="Fechar Ticket", style=discord.ButtonStyle.secondary, custom_id="btn_ticket_fechar", emoji="🔒")
    async def btn_fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if discord.utils.get(interaction.user.roles, id=ID_ATENDENTE) is None and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Só a equipe pode fechar!", ephemeral=True)
            return
        await interaction.response.send_message("Ticket será fechado em 5 segundos...")
        await asyncio.sleep(5)
        try:
            await interaction.channel.delete()
        except:
            pass

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator or ctx.author.guild_permissions.manage_channels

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
    embed = discord.Embed(title="Avalie sua compra!", description=f"{membro.mention} sua compra foi finalizada!\n\nPode deixar sua avaliacao em <#{ID_AVALIACAO}>? Ajuda muito a loja a crescer!\n\nE so mandar uma mensagem la contando como foi o atendimento e a entrega!", color=PRETO)
    await ctx.send(embed=embed)
    try:
        await membro.send(f"Opa! Sua compra na SD MARKET foi finalizada!\nPode avaliar a gente em <#{ID_AVALIACAO}>? Valeu demais!")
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
        await ctx.send("Usa assim: `!pix @pessoa`", delete_after=10)
        return
    if chave_pix is None:
        chave_pix = CHAVE_PIX_PADRAO
    embed = discord.Embed(title="Pagamento via PIX - SD MARKET", description=f"{membro.mention} segue a chave PIX para pagamento:\n\n**Chave PIX:**\n`{chave_pix}`\n\nFaz o pagamento e manda o comprovante aqui no ticket!", color=PRETO)
    embed.set_footer(text="SD MARKET - Aguarde a confirmacao do atendente")
    await ctx.send(embed=embed)
    try:
        await membro.send(f"SD MARKET - Segue sua chave PIX para pagamento:\n\n**Chave:** `{chave_pix}`\n\nFaz o pagamento e manda o comprovante no ticket!")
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
    embed = discord.Embed(title="🎉 SORTEIO - SD MARKET", description=f"**Prêmio:** {premio}\n\n**Vencedores:** {qtd}\n**Termina em:** {tempo}\n\nClique no botão **Participar** para entrar!", color=PRETO)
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
            await ctx.send("Sorteando agora... 🎉", delete_after=5)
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
    categoria_entrega = bot.get_channel(ID_CATEGORIA_ENTREGA)
    if categoria_entrega:
        await ctx.channel.edit(category=categoria_entrega)
    try:
        await ctx.channel.purge(limit=100)
    except:
        pass
    embed = discord.Embed(title="Pagamento Confirmado!", description="Seu pagamento foi confirmado!\n\n**Aguarde que um moderador ira pagar os seus Robux.**\n\nNao se preocupe, ja estamos cuidando do seu pedido!\nAssim que for pago, avisamos aqui mesmo no ticket.", color=PRETO)
    embed.set_footer(text="SD MARKET - Entrega em ate 72 horas")
    await ctx.send(embed=embed)

@bot.command(name="pagamento")
async def cmd_pagamento(ctx):
    await cmd_pago(ctx)

@bot.command(name="fechar")
async def cmd_fechar(ctx):
    if not ctx.channel.name.startswith("ticket-"):
        await ctx.send("Use só dentro de um ticket!", delete_after=5)
        return
    if not is_equipe(ctx):
        await ctx.send("Só a equipe pode usar!", delete_after=5)
        return
    await ctx.send("Ticket será fechado em 5 segundos...")
    await asyncio.sleep(5)
    try: await ctx.channel.delete()
    except: pass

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
    await ctx.send("✅ Pronto! Agora quem entrar só vê #regras e #entrada até aceitar!")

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
            await interaction.response.send_message(f"Esse ticket já foi assumido por {atendente_atual.splitlines()[0]}!", ephemeral=True)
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
        embed_ticket = discord.Embed(title="NOVO PEDIDO | SD MARKET", description=f"Olá {interaction.user.mention}! Obrigado por comprar na SD MARKET.\n\nAguarde um atendente, já já te atendemos!", color=PRETO)
        embed_ticket.add_field(name="Cliente", value=f"{interaction.user.mention}\nNick: {self.nick.value}", inline=True)
        embed_ticket.add_field(name="Pedido", value=f"Nick: {self.nick.value}\nQtd: {self.quantidade.value}\nMétodo: {self.metodo.value}", inline=False)
        await canal.send(embed=embed_ticket, view=ViewTicketControles())
        canal_atend = bot.get_channel(ID_ATENDIMENTO)
        if canal_atend:
            embed_atend = discord.Embed(title="NOVO TICKET - PAGAMENTO", description="Um novo ticket foi criado e está aguardando atendimento.", color=PRETO)
            embed_atend.add_field(name="Cliente", value=f"{interaction.user.mention}\nNick: {self.nick.value}", inline=True)
            embed_atend.add_field(name="Atendente", value="Aguardando...", inline=True)
            embed_atend.add_field(name="Ticket", value=f"{canal.mention}", inline=True)
            embed_atend.add_field(name="Pedido", value=f"Nick: {self.nick.value}\nQtd: {self.quantidade.value}\nMétodo: {self.metodo.value}", inline=False)
            embed_atend.set_footer(text="SD MARKET - Clique em Assumir Atendimento para atender")
            await canal_atend.send(embed=embed_atend, view=ViewAtendimento())
        await interaction.response.send_message(f"Ticket criado! Vá para {canal.mention}", ephemeral=True)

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
        e1 = discord.Embed(title="👑 REGRAS OFICIAIS | SD MARKET", description="Seja bem-vindo(a) à **SD MARKET**.\n\nPara garantir um ambiente seguro, organizado e respeitoso para todos os membros, estabelecemos as seguintes regras. A permanência no servidor implica ciência e compromisso com o cumprimento de todas as disposições abaixo.", color=PRETO)
        e1.add_field(name="1. Respeito e Conteúdo Sensível", value="É expressamente proibido publicar, compartilhar ou promover qualquer conteúdo discriminatório, incluindo racismo, homofobia, xenofobia, discurso de ódio, preconceito ou qualquer forma de desrespeito a outros membros.", inline=False)
        e1.add_field(name="2. Privacidade e Proteção de Dados (Doxxing)", value="É terminantemente proibido divulgar informações pessoais de terceiros sem autorização, incluindo endereços, documentos, números de telefone, dados privados ou qualquer informação que possa comprometer a segurança de alguém.\n\nO descumprimento desta regra poderá resultar em banimento imediato e permanente.", inline=False)
        e1.add_field(name="3. Conteúdo Impróprio (NSFW)", value="Não é permitido compartilhar conteúdo sexual, explícito, pornográfico ou impróprio em nenhum canal do servidor, tampouco utilizar imagens, nomes ou descrições inadequadas no perfil.", inline=False)
        e1.add_field(name="4. Utilização dos Canais", value="Cada canal deverá ser utilizado exclusivamente para sua finalidade. São proibidos spam, flood, mensagens repetitivas e qualquer comportamento que prejudique a organização do servidor.\n\nEm caso de dúvidas, utilize o canal **#dúvidas**.", inline=False)
        e1.add_field(name="5. Divulgação e Publicidade", value="É proibida a divulgação de lojas, servidores, comunidades, produtos ou serviços externos sem autorização prévia da administração.", inline=False)
        e1.add_field(name="6. Compras e Negociações", value="Toda compra realizada por meio da SD MARKET está sujeita aos Termos de Compra e às demais políticas da loja. Antes de efetuar qualquer pagamento, o cliente deverá ler e compreender todas as condições estabelecidas.", inline=False)
        e1.add_field(name="7. Termos de Serviço do Discord", value="Todos os membros deverão respeitar integralmente os Termos de Serviço e as Diretrizes da Comunidade do Discord.\n\nA idade mínima para utilização da plataforma é de 13 anos no Brasil, observadas as exigências aplicáveis.", inline=False)
        e1.add_field(name="8. Medidas Administrativas", value="O descumprimento das regras poderá resultar em advertência, restrição de acesso, expulsão ou banimento, conforme a gravidade da infração e a avaliação da administração.", inline=False)
        e2 = discord.Embed(title="📜 TERMOS DE COMPRA | SD MARKET", description="Ao realizar qualquer pedido, o cliente declara estar ciente e de acordo com as condições abaixo.", color=PRETO)
        e2.add_field(name="1. Confirmação do Pagamento", value="A entrega do produto somente será iniciada após a confirmação e a identificação do pagamento pela loja.", inline=False)
        e2.add_field(name="2. Política de Reembolso", value="O reembolso será aplicável em caso de não entrega do produto por responsabilidade da loja, respeitadas as condições legais aplicáveis. Quando devido, o procedimento será realizado em até 48 horas.", inline=False)
        e2.add_field(name="3. Prazo de Entrega", value="O prazo estimado para entrega é de até 72 horas após a confirmação do pagamento, podendo ocorrer antes, conforme a disponibilidade e a demanda da loja.", inline=False)
        e2.add_field(name="4. Responsabilidade Após a Entrega", value="Após a confirmação da entrega, o cliente passa a ser responsável pela utilização e conservação do produto, sem prejuízo dos direitos legais aplicáveis.\n\nA garantia não cobre problemas decorrentes de mau uso, utilização inadequada ou alterações realizadas pelo próprio cliente.", inline=False)
        e2.add_field(name="5. Compras Realizadas por Menores de Idade", value="Ao realizar uma compra, o cliente menor de idade declara possuir autorização de seus responsáveis legais para efetuar a transação.", inline=False)
        e2.add_field(name="6. Responsabilidade pelas Informações Fornecidas", value="O cliente deverá fornecer informações completas, corretas e atualizadas, incluindo nome de usuário, identificação da conta e dados necessários para a entrega.\n\nInformações incorretas ou incompletas poderão ocasionar atrasos ou impossibilitar a entrega, sem afastar os direitos do consumidor.", inline=False)
        e2.add_field(name="7. Abandono de Atendimento", value="Tickets sem qualquer manifestação do cliente por mais de 48 horas poderão ser encerrados pela equipe.\n\nO encerramento do atendimento não elimina eventuais obrigações legais da loja nem representa perda automática de direitos a reembolso.", inline=False)
        e2.add_field(name="8. Aceitação dos Termos", value="A realização de um pedido representa a ciência e a concordância do cliente com as condições aqui estabelecidas, respeitada a legislação aplicável.", inline=False)
        e2.add_field(name="9. Reembolsos e Pendências da Roblox", value="Após a entrega, eventuais alterações, retenções ou reembolsos realizados diretamente pela plataforma Roblox serão analisados conforme sua origem e responsabilidade.\n\nA SD MARKET não possui controle sobre os procedimentos internos da plataforma.", inline=False)
        e3 = discord.Embed(title="🏪 RESPONSABILIDADES DA LOJA | SD MARKET", description="A SD MARKET compromete-se a manter um atendimento organizado, transparente e responsável.", color=PRETO)
        e3.add_field(name="1. Entrega", value="Realizar a entrega dos produtos em até 72 horas após a confirmação do pagamento, conforme as condições estabelecidas.", inline=False)
        e3.add_field(name="2. Privacidade", value="Utilizar os dados fornecidos pelos clientes exclusivamente para finalidades relacionadas ao atendimento, processamento e entrega dos pedidos, observada a legislação de proteção de dados.", inline=False)
        e3.add_field(name="3. Suporte", value="Disponibilizar canais oficiais de atendimento para esclarecimento de dúvidas, acompanhamento de pedidos e resolução de problemas.", inline=False)
        e3.add_field(name="4. Registro e Armazenamento", value="Manter registros de atendimentos, comprovantes e informações relevantes dos pedidos para fins de organização, segurança e comprovação das transações, respeitando os prazos e limites legais de armazenamento.", inline=False)
        e4 = discord.Embed(title="👤 RESPONSABILIDADES DO CLIENTE | SD MARKET", description="Para garantir uma negociação segura e eficiente, o cliente deverá cumprir as seguintes condições:", color=PRETO)
        e4.add_field(name="1. Conferência do Pedido", value="Verificar atentamente o produto, a quantidade e o valor antes de confirmar a compra.", inline=False)
        e4.add_field(name="2. Pagamento", value="Realizar o pagamento por meios próprios e autorizados. Clientes menores de idade deverão possuir autorização de seus responsáveis legais.", inline=False)
        e4.add_field(name="3. Informações Corretas", value="Fornecer corretamente o nome de usuário, os dados da conta e as informações necessárias para a entrega.\n\nErros nas informações fornecidas poderão ocasionar atrasos ou falhas na entrega.", inline=False)
        e5 = discord.Embed(title="📌 POLÍTICA DE REEMBOLSO E CANCELAMENTO", description=" ", color=PRETO)
        e5.add_field(name="1. Produtos Digitais", value="Após a entrega e a disponibilização do produto, não serão realizados reembolsos por simples arrependimento, ressalvadas as hipóteses previstas na legislação aplicável.", inline=False)
        e5.add_field(name="2. Cancelamento", value="O cancelamento poderá ser solicitado antes do início do processo de entrega, sujeito à análise do pedido e às condições legais aplicáveis.", inline=False)
        e5.add_field(name="3. Erros nas Informações de Compra", value="O cliente deverá conferir cuidadosamente as informações fornecidas, incluindo a Gamepass e os dados necessários para a entrega.\n\nProblemas decorrentes de informações incorretas serão analisados individualmente, sem prejuízo dos direitos legais do consumidor.", inline=False)
        e5.add_field(name="4. Falha na Prestação do Serviço", value="Caso a loja não realize a entrega por responsabilidade própria, o cliente terá direito às soluções previstas na legislação aplicável, incluindo o reembolso integral quando cabível.", inline=False)
        e5.add_field(name="5. Fraudes e Chargebacks", value="Tentativas comprovadas de fraude, contestação indevida de pagamentos ou utilização de mecanismos de pagamento de má-fé poderão resultar em bloqueio de atendimento e banimento do servidor, sem prejuízo das medidas cabíveis.", inline=False)
        e6 = discord.Embed(title="⚖️ ROBLOX E ROBUX PENDENTES | SD MARKET", description=" ", color=PRETO)
        e6.add_field(name="1. Responsabilidade pela Conta", value="Após a entrega, o cliente será responsável pela segurança e utilização de sua própria conta, respeitadas as obrigações da loja e os direitos legais aplicáveis.", inline=False)
        e6.add_field(name="2. Independência da Plataforma", value="A SD MARKET é uma loja independente e não possui vínculo oficial, parceria ou representação da Roblox Corporation.", inline=False)
        e6.add_field(name="3. Robux Pendentes (Pending Robux)", value="Após a compra por meio de Gamepass, os Robux poderão permanecer pendentes na plataforma Roblox.\n\nO prazo informado pela plataforma pode variar, sendo estimado geralmente entre 3 e 7 dias. Esse período corresponde ao processamento da própria Roblox e não representa, por si só, atraso na entrega por parte da loja.", inline=False)
        e7 = discord.Embed(title="📌 ALTERAÇÕES NOS TERMOS", description="A SD MARKET reserva-se o direito de atualizar ou modificar estes termos sempre que necessário, visando aprimorar a segurança, a organização e a qualidade dos serviços.\n\nAs alterações serão comunicadas pelos canais oficiais quando aplicável.", color=PRETO)
        e7.add_field(name="🎫 CANAL DE ATENDIMENTO", value="Em caso de dúvidas, problemas com pedidos, pagamentos ou entregas, entre em contato com nossa equipe por meio do canal oficial de **tickets de atendimento**.\n\nNossa equipe estará disponível para prestar o suporte necessário.", inline=False)
        e7.set_footer(text="SD MARKET © 2026 • Transparência, segurança e compromisso em cada negociação.")
        await canal_regras.send(embed=e1)
        await canal_regras.send(embed=e2)
        await canal_regras.send(embed=e3)
        await canal_regras.send(embed=e4)
        await canal_regras.send(embed=e5)
        await canal_regras.send(embed=e6)
        await canal_regras.send(embed=e7, view=ViewRegras())
    canal_compre = bot.get_channel(ID_COMPRE)
    if canal_compre:
        async for m in canal_compre.history(limit=20):
            try: await m.delete()
            except: pass
        embed_ticket = discord.Embed(title="✦ COMPRAR | SD MARKET", description="✦ Olá! Bem-vindo(a) à SD MARKET!\nÉ um prazer ter você por aqui!\n\n➤ Agradecemos pela preferência e pela confiança em nossa loja. ♡\n➤ Deseja comprar Robux? É simples! Clique no botão abaixo e abra um ticket para realizar seu pedido.\n➤ Nossa equipe estará disponível para atender você e esclarecer suas dúvidas.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
        await canal_compre.send(embed=embed_ticket, view=ViewPainelCompra())
    canal_calc = bot.get_channel(ID_CALC)
    if canal_calc:
        async for m in canal_calc.history(limit=20):
            try: await m.delete()
            except: pass
        e1 = discord.Embed(title="☀️ Calculadora de Robux", description="Consulte os valores e simule a sua compra de forma rápida e segura.", color=PRETO)
        e1.add_field(name="☀️ Robux por Game Pass", value="Informe a quantidade de Robux desejada e consulte os valores com e sem taxa.", inline=False)
        e1.set_image(url=LINK_BANNER_CALC)
        await canal_calc.send(embed=e1, view=ViewCalcGamePass())
        e2 = discord.Embed(title="☀️ Robux via Pluss", description="Informe a quantidade de Robux desejada e consulte o valor via Pluss.\n\nEquipe Swift Buxx | Selecione uma das opções abaixo para iniciar a simulação", color=PRETO)
        await canal_calc.send(embed=e2, view=ViewCalcPluss())
    canal_av = bot.get_channel(ID_AVALIACAO)
    if canal_av:
        async for m in canal_av.history(limit=20):
            try:
                if m.author == bot.user:
                    await m.delete()
            except: pass
        embed_av = discord.Embed(title="⭐ AVALIAÇÕES | SD MARKET", description="Comprou na SD MARKET? Conta pra gente como foi!\n\nManda aqui sua avaliação, o que achou do atendimento e da entrega!\n\nSua avaliação ajuda muito a loja a crescer!", color=PRETO)
        embed_av.set_footer(text="SD MARKET • Obrigado pela confiança!")
        await canal_av.send(embed=embed_av)
    await ctx.send("Pronto! ✅")

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(ViewRegras())
    bot.add_view(ViewPainelCompra())
    bot.add_view(ViewCalcGamePass())
    bot.add_view(ViewCalcPluss())
    bot.add_view(ViewAtendimento())
    bot.add_view(ViewTicketControles())
    bot.add_view(ViewSorteio())

bot.run(TOKEN)
