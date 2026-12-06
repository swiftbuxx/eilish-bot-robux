import discord
from discord.ext import commands
import asyncio
import os

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ===== CONFIG - SEUS IDS =====
CANAL_REGRAS_ID = 1579181913690607709
CANAL_COMPRE_AQUI_ID = 1577758207185522698
CATEGORIA_PAGAMENTO_ID = 1577759156516167690
CATEGORIA_ENTREGA_ID = 1577759226523160597
CARGO_STAFF_ID = 1577743073264279675
CANAL_PRIVADO_ATENDIMENTO_ID = 1577758128626208869
SEU_ID = 1268687547026903285

# CORES - PRETO E BRANCO
PRETO = 0x000000
BRANCO = 0xFFFFFF

tickets_abertos = {}
TABELA_PLUSS = {100: 5.90, 200: 11.90, 300: 16.90, 400: 21.90, 500: 26.90, 600: 30.90, 700: 36.90, 800: 40.90, 900: 45.90, 1000: 52.90}

# ===== 1. CALCULADORA =====
class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    quantidade = discord.ui.TextInput(label="Quantidade de Robux", placeholder="Ex: 1000", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        try: qtd = int(self.quantidade.value.replace(".", "").replace(",", ""))
        except: await interaction.response.send_message("❌ Informe apenas números.", ephemeral=True); return
        preco_sem = (qtd / 1000) * 34.90
        preco_com = (qtd / 1000) * 45.00
        recebe_sem = int(qtd * 0.7)
        gamepass_com = int(qtd / 0.7 + 0.99)
        qtd_fmt = f"{qtd:,}".replace(",", ".")
        embed = discord.Embed(title="🧮 Calculadora de Robux", color=PRETO)
        embed.add_field(name="🧾 Consulta", value=f"Quantidade informada: **{qtd_fmt} Robux**", inline=False)
        embed.add_field(name="⛔ Sem taxa", value=f"Pague R${preco_sem:.2f}.\nO Roblox desconta 30% e você recebe **{recebe_sem:,} Robux**.\nPara a gamepass, o valor fica em **{qtd_fmt} Robux**.".replace(",", "."), inline=False)
        embed.add_field(name="🟥 Com taxa", value=f"Pague R${preco_com:.2f}.\nVocê recebe **{qtd_fmt} Robux**.\nPara receber esse valor, a gamepass deve custar **{gamepass_com:,} Robux**.".replace(",", "."), inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

class ModalPluss(discord.ui.Modal, title="Robux via Pluss"):
    quantidade = discord.ui.TextInput(label="Quantidade de Robux", placeholder="Ex: 1000", required=True)
    async def on_submit(self, interaction: discord.Interaction):
        try: qtd = int(self.quantidade.value.replace(".", "").replace(",", ""))
        except: await interaction.response.send_message("❌ Informe apenas números.", ephemeral=True); return
        preco = TABELA_PLUSS.get(qtd, qtd * 0.0529)
        qtd_fmt = f"{qtd:,}".replace(",", ".")
        embed = discord.Embed(title="🧮 Calculadora de Robux", color=PRETO)
        embed.add_field(name="🧾 Consulta", value=f"Quantidade informada: **{qtd_fmt} Robux**", inline=False)
        embed.add_field(name="💜 Via Pluss", value=f"Pague R${preco:.2f}.\nVocê recebe **{qtd_fmt} Robux**.", inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

class ViewCalculadora(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="calcular via pass", style=discord.ButtonStyle.secondary, emoji="🔵", custom_id="btn_calcular_pass")
    async def btn_gp(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalGamePass())
    @discord.ui.button(label="calcular via pluss", style=discord.ButtonStyle.secondary, emoji="🔵", custom_id="btn_calcular_pluss")
    async def btn_pl(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalPluss())

@bot.command()
async def calculadora(ctx):
    embed = discord.Embed(title="🧮 Calculadora de Robux", description="Descubra quanto custa uma quantidade de Robux ou quantos Robux você consegue comprar.", color=PRETO)
    embed.add_field(name="🔵 Robux por Game Pass", value="Informe a quantidade de Robux desejada e consulte os valores com e sem taxa.", inline=False)
    embed.add_field(name="🔵 Robux via Pluss", value="Informe a quantidade de Robux desejada e consulte o valor via Pluss.", inline=False)
    embed.set_footer(text="🌟 Equipe SD MARKET | Selecione uma das opções acima para iniciar a simulação")
    msg = await ctx.send(embed=embed, view=ViewCalculadora())
    await msg.pin()

# ===== 2. REGRAS + TERMOS =====
class ViewRegras(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="Termos de Compra", style=discord.ButtonStyle.secondary, emoji="📜", custom_id="btn_termos_compra")
    async def btn_termos(self, interaction: discord.Interaction, button: discord.ui.Button):
        e1 = discord.Embed(title="📜 TERMOS DE COMPRA | SD MARKET", description="Ao realizar qualquer pedido, você concorda com todas as condições abaixo.", color=PRETO)
        e1.add_field(name="1º - Confirmação do Pagamento", value="O produto só será entregue após a confirmação do pagamento!", inline=False)
        e1.add_field(name="2º - Reembolsos", value="Reembolso só se o produto não for entregue! Em até 48 horas.", inline=False)
        e1.add_field(name="3º - Prazo de Entrega", value="Entrega em até 72 horas após confirmação!", inline=False)
        e1.add_field(name="4º - Responsabilidade Pós-Entrega", value="Após a entrega, não nos responsabilizamos mais. Garantia não cobre mau uso!", inline=False)
        e1.add_field(name="5º - Autorização Para Menores", value="Menor comprando = presume que os responsáveis autorizaram!", inline=False)
        e1.add_field(name="6º - Responsabilidade do Cliente", value="Forneça informações corretas. Erro seu = atraso ou erro na entrega!", inline=False)
        e1.add_field(name="7º - Abandono de Compra", value="Ticket abandonado +48h = fechado, sem entrega ou reembolso!", inline=False)
        e1.add_field(name="8º - Aceitação", value="Ao comprar, você concorda automaticamente com todos os termos!", inline=False)
        e1.add_field(name="9º - Reembolsos Roblox", value="Não nos responsabilizamos por reembolsos feitos pelo próprio Roblox após a entrega.", inline=False)
        e2 = discord.Embed(title="🏪 RESPONSABILIDADES DA LOJA | SD MARKET", color=BRANCO)
        e2.add_field(name="📌 Responsabilidades da Loja", value="**1. Entrega:** Até 72h após confirmação do pagamento.\n\n**2. Privacidade:** Seus dados só usados pra entrega.\n\n**3. Suporte:** Canais oficiais pra dúvidas e problemas.\n\n**4. Armazenamento:** Guardamos prints, logs e comprovantes como prova.", inline=False)
        e3 = discord.Embed(title="👤 RESPONSABILIDADES DO CLIENTE | SD MARKET", color=PRETO)
        e3.add_field(name="📌 Responsabilidades do Cliente", value="**1. Conferência:** Confira preço e quantidade antes.\n\n**2. Pagamento:** Pagamento tem que ser seu. Menor = presume autorização dos responsáveis.\n\n**3. Informações Corretas:** Nick exato, Gamepass certinha. Erro seu = sem reembolso.", inline=False)
        e3.add_field(name="📌 Política de Reembolso e Cancelamento", value="**1. Produtos Digitais:** Sem reembolso após entrega.\n\n**2. Cancelamento:** Só antes da entrega começar.\n\n**3. Erros de Compra:** Erro na Gamepass = sem reembolso.\n\n**4. Falha da Loja:** Se a gente não entregar = reembolso integral.\n\n**5. Fraudes e Chargebacks:** Chargeback indevido = ban imediato.", inline=False)
        e4 = discord.Embed(title="⚖️ ROBLOX / PENDING | SD MARKET", color=BRANCO)
        e4.add_field(name="📌 Roblox", value="**1.** Após entrega, uso da conta é só seu.\n\n**2.** Sem vínculo com a Roblox Corporation.\n\n**3. Pending Robux:** Gamepass fica em Pending 3 a 7 dias pelo Roblox. Não é atraso da loja.", inline=False)
        e4.add_field(name="📌 Alterações nos Termos", value="Podemos alterar os termos a qualquer momento.", inline=False)
        e4.add_field(name="📌 Canal de Atendimento", value="Dúvidas? Abre ticket de entrega.", inline=False)
        e4.set_footer(text="SD MARKET • Ao comprar você concorda com todos os termos")
        await interaction.response.send_message(embeds=[e1, e2, e3, e4], ephemeral=True)

# ===== 3. PREÇOS =====
@bot.command()
async def precos(ctx):
    embed = discord.Embed(title="Tabela de Preços - Roblox Plus", color=PRETO)
    embed.description = "➔ **100 Robux — R$ 5,90**\n➔ **200 Robux — R$ 11,90**\n➔ **300 Robux — R$ 16,90**\n➔ **400 Robux — R$ 21,90**\n➔ **500 Robux — R$ 26,90**\n➔ **600 Robux — R$ 30,90**\n➔ **700 Robux — R$ 36,90**\n➔ **800 Robux — R$ 40,90**\n➔ **900 Robux — R$ 45,90**\n➔ **1.000 Robux — R$ 52,90**"
    embed.set_footer(text="SD MARKET • Via Pluss")
    msg = await ctx.send(embed=embed)
    await msg.pin()
    embed2 = discord.Embed(title="Tabela de Preços - Game Pass", color=BRANCO)
    embed2.description = "➔ **100 Robux — R$ 4,60**\n➔ **200 Robux — R$ 9,20**\n➔ **300 Robux — R$ 13,80**\n➔ **400 Robux — R$ 18,40**\n➔ **500 Robux — R$ 23,00**\n➔ **600 Robux — R$ 27,60**\n➔ **700 Robux — R$ 32,20**\n➔ **800 Robux — R$ 36,80**\n➔ **900 Robux — R$ 41,40**\n➔ **1.000 Robux — R$ 46,00**"
    embed2.set_footer(text="SD MARKET • Via Game Pass - Com taxa")
    await ctx.send(embed=embed2)

# ===== 4. TICKET =====
class SelectCompra(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Robux", description="Querendo adquirir seus Robux? Clique aqui.", emoji="🔴", value="robux"),
            discord.SelectOption(label="Gamepass", description="Querendo adquirir sua Gamepass? Clique aqui.", emoji="⭐", value="gamepass"),
        ]
        super().__init__(placeholder="Escolha qual opção deseja comprar...", options=options, custom_id="select_compra")
    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalTicketEntrega(produto=self.values[0]))

class ViewPainelCompra(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelectCompra())

class ModalTicketEntrega(discord.ui.Modal, title="📦 Ticket de Compra"):
    def __init__(self, produto):
        super().__init__()
        self.produto = produto
        self.nick = discord.ui.TextInput(label="Qual é seu Nick?", placeholder="Nick do roblox:", required=True, max_length=30)
        self.quantidade = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 1000", required=True, max_length=10)
        self.metodo = discord.ui.TextInput(label="Método de Recebimento", placeholder="Ex: Gamepass ou Pluss", required=True, max_length=20)
        self.add_item(self.nick)
        self.add_item(self.quantidade)
        self.add_item(self.metodo)
    async def on_submit(self, interaction: discord.Interaction):
        await criar_ticket_entrega(interaction, produto=self.produto, nick=self.nick.value, quantidade=self.quantidade.value, metodo=self.metodo.value)

class ViewPainelAtendente(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="💰 Confirmar Pagamento", style=discord.ButtonStyle.success, custom_id="btn_confirmar_pagamento")
    async def confirmar(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff = interaction.guild.get_role(CARGO_STAFF_ID)
        if staff not in interaction.user.roles and interaction.user.id != SEU_ID:
            await interaction.response.send_message("❌ Só atendente pode confirmar pagamento!", ephemeral=True); return
        canal = interaction.channel
        categoria_entrega = interaction.guild.get_channel(CATEGORIA_ENTREGA_ID)
        nome_limpo = canal.name.replace("⏳-aguardando-", "").replace("⏳-", "").replace("📦-pago-", "").replace("✅-entregue-", "")
        novo_nome = f"📦-pago-{nome_limpo}"
        try: await canal.edit(name=novo_nome, category=categoria_entrega)
        except Exception as e: await interaction.response.send_message(f"❌ Erro ao mover: {e}", ephemeral=True); return
        await canal.send(f"✅ **PAGAMENTO CONFIRMADO!**\n\n{interaction.user.mention} confirmou seu pagamento! Agora vamos fazer sua entrega! 🔥\n\n⏳ Entrega em até 72h!")
        await interaction.response.send_message(f"✅ Pagamento confirmado! Ticket movido pra ENTREGA e renomeado pra `{novo_nome}`", ephemeral=True)
    @discord.ui.button(label="✅ Marcar como Entregue", style=discord.ButtonStyle.primary, custom_id="btn_marcar_entregue")
    async def entregue(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff = interaction.guild.get_role(CARGO_STAFF_ID)
        if staff not in interaction.user.roles and interaction.user.id != SEU_ID:
            await interaction.response.send_message("❌ Só atendente pode marcar como entregue!", ephemeral=True); return
        canal = interaction.channel
        nome_limpo = canal.name.replace("⏳-aguardando-", "").replace("⏳-", "").replace("📦-pago-", "").replace("✅-entregue-", "")
        novo_nome = f"✅-entregue-{nome_limpo}"
        try: await canal.edit(name=novo_nome)
        except: pass
        await canal.send(f"🎉 **ENTREGA CONCLUÍDA!**\n\nSeu Robux foi entregue! Obrigado pela compra na SD MARKET! ❤️\n\nTicket vai fechar em 10 segundos...")
        await interaction.response.send_message(f"✅ Marcado como entregue! Nome mudado pra `{novo_nome}`", ephemeral=True)
        await asyncio.sleep(10)
        for uid, ch_id in list(tickets_abertos.items()):
            if ch_id == canal.id: del tickets_abertos[uid]
        try: await canal.delete()
        except: pass
    @discord.ui.button(label="🔒 Fechar Ticket", style=discord.ButtonStyle.danger, custom_id="btn_fechar_ticket")
    async def fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🔒 Fechando ticket em 5 segundos...", ephemeral=False)
        await asyncio.sleep(5)
        for uid, ch_id in list(tickets_abertos.items()):
            if ch_id == interaction.channel.id: del tickets_abertos[uid]
        try: await interaction.channel.delete()
        except: pass

class ViewAtenderTicket(discord.ui.View):
    def __init__(self, canal_ticket_id):
        super().__init__(timeout=None)
        self.canal_ticket_id = canal_ticket_id
    @discord.ui.button(label="✅ Assumir Atendimento", style=discord.ButtonStyle.success, custom_id="btn_assumir_ticket")
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        canal_ticket = interaction.guild.get_channel(self.canal_ticket_id)
        if not canal_ticket: await interaction.response.send_message("❌ Ticket já foi fechado!", ephemeral=True); return
        await canal_ticket.send(f"👋 {interaction.user.mention} assumiu seu atendimento! Manda seu comprovante e nick que ele já te atende! 🔥")
        await interaction.response.send_message(f"✅ Você assumiu {canal_ticket.mention}!", ephemeral=True)
        button.disabled = True
        button.label = f"Atendido por {interaction.user.name}"
        try: await interaction.message.edit(view=self)
        except: pass
    @discord.ui.button(label="👀 Ir para o Ticket", style=discord.ButtonStyle.primary, custom_id="btn_ir_ticket")
    async def ir_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        canal_ticket = interaction.guild.get_channel(self.canal_ticket_id)
        if canal_ticket: await interaction.response.send_message(f"Clica aqui: {canal_ticket.mention}", ephemeral=True)
        else: await interaction.response.send_message("❌ Ticket já fechado!", ephemeral=True)

async def criar_ticket_entrega(interaction, produto, nick, quantidade, metodo):
    user = interaction.user
    if user.id in tickets_abertos:
        canal_ex = interaction.guild.get_channel(tickets_abertos[user.id])
        if canal_ex: await interaction.response.send_message(f"❌ Você já tem um ticket aberto: {canal_ex.mention}", ephemeral=True); return
        else: del tickets_abertos[user.id]
    guild = interaction.guild
    staff = guild.get_role(CARGO_STAFF_ID)
    categoria_pagamento = guild.get_channel(CATEGORIA_PAGAMENTO_ID)
    overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), user: discord.PermissionOverwrite(read_messages=True, send_messages=True), guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
    if staff: overwrites[staff] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
    nome_limpo = nick.lower().replace(" ", "-")[:20]
    nome = f"⏳-aguardando-{nome_limpo}"[:30]
    canal = await guild.create_text_channel(name=nome, category=categoria_pagamento, overwrites=overwrites)
    tickets_abertos[user.id] = canal.id
    embed = discord.Embed(title="📦 TICKET DE COMPRA | SD MARKET", color=BRANCO)
    embed.add_field(name="1. Qual é seu Nick?", value=f"**{nick}**", inline=False)
    embed.add_field(name="2. Quantos Robux?", value=f"**{quantidade}**", inline=False)
    embed.add_field(name="3. Método de Recebimento", value=f"**{metodo}**", inline=False)
    embed.add_field(name="📦 Produto", value=f"**{produto.capitalize()}**", inline=False)
    embed.add_field(name="📌 Agora manda:", value="1️⃣ **Comprovante de pagamento**\n2️⃣ **Print da sua Gamepass**", inline=False)
    embed.set_footer(text="SD MARKET • Aguardando pagamento")
    await canal.send(content=f"{user.mention} {staff.mention if staff else ''}", embed=embed, view=ViewPainelAtendente())
    await interaction.response.send_message(f"✅ Ticket criado: {canal.mention}", ephemeral=True)
    canal_privado = guild.get_channel(CANAL_PRIVADO_ATENDIMENTO_ID)
    if canal_privado:
        embed_log = discord.Embed(title="🔔 NOVO TICKET ⏳ PAGAMENTO!", color=PRETO)
        embed_log.add_field(name="👤 Cliente", value=f"{user.mention}\n`{nick}`", inline=True)
        embed_log.add_field(name="🎟️ Ticket", value=f"{canal.mention}", inline=True)
        embed_log.add_field(name="🎮 Pedido", value=f"**Produto:** {produto}\n**Nick:** {nick}\n**Qtd:** {quantidade} Robux\n**Método:** {metodo}", inline=False)
        await canal_privado.send(content=f"<@{SEU_ID}> {staff.mention if staff else ''} 🔔 **Ticket novo!**", embed=embed_log, view=ViewAtenderTicket(canal.id))

@bot.command()
async def tickets(ctx):
    embed = discord.Embed(title="╭━► TICKET DE COMPRA", color=PRETO)
    embed.description = "📌 **Os robux serão entregues o mais rápido possível, após a sua compra!**\n\n• **Como Comprar:**\n➔ Selecione o produto que deseja.\n➔ Aguarde um atendente entrar em contato com você no chat do ticket criado.\n\n• Veja #preços para ver a tabela completa.\n\n• Use #calculadora para calcular valores de Robux.\n\n• Em caso de dúvidas ou bugs, entre em contato com #suporte\n\n🛒 **Para estar criando um ticket, basta selecionar a opção de acordo com o que deseja comprar.**"
    msg = await ctx.send(embed=embed, view=ViewPainelCompra())
    await msg.pin()

@bot.event
async def on_ready():
    bot.add_view(ViewCalculadora())
    bot.add_view(ViewRegras())
    bot.add_view(ViewPainelCompra())
    bot.add_view(ViewPainelAtendente())
    await bot.change_presence(activity=discord.Game(name="SD MARKET"))
    print(f"Bot online: {bot.user}")
    canal_regras = bot.get_channel(CANAL_REGRAS_ID)
    if canal_regras:
        embed = discord.Embed(title="👑 REGRAS | SD MARKET", color=PRETO)
        embed.add_field(name="1º - Conteúdo Sensível", value="Proibido discurso de ódio, racismo, homofobia, etc.", inline=False)
        embed.add_field(name="2º - Doxxing", value="Doxxing = remoção imediata.", inline=False)
        embed.add_field(name="3º - NSFW", value="Proibido NSFW no servidor e no perfil.", inline=False)
        embed.add_field(name="4º - Uso dos Canais", value="Sem spam, flood. Dúvida? Use #dúvidas.", inline=False)
        embed.add_field(name="5º - Divulgação", value="Proibido divulgar sua loja / servidor.", inline=False)
        embed.add_field(name="6º - Compras", value="Ao comprar, você concorda com os termos.", inline=False)
        embed.add_field(name="7º - Discord ToS", value="Respeite o ToS do Discord. Mínimo 13 anos no Brasil.", inline=False)
        await canal_regras.send(embed=embed, view=ViewRegras())
    canal_compre = bot.get_channel(CANAL_COMPRE_AQUI_ID)
    if canal_compre:
        embed2 = discord.Embed(title="╭━► TICKET DE COMPRA", color=PRETO)
        embed2.description = "📌 **Os robux serão entregues o mais rápido possível, após a sua compra!**\n\n• **Como Comprar:**\n➔ Selecione o produto que deseja.\n➔ Aguarde um atendente entrar em contato com você no chat do ticket criado.\n\n• Veja #preços para ver a tabela completa.\n\n• Use #calculadora para calcular valores de Robux.\n\n🛒 **Para estar criando um ticket, basta selecionar a opção de acordo com o que deseja comprar.**"
        await canal_compre.send(embed=embed2, view=ViewPainelCompra())

TOKEN = os.getenv("TOKEN")
bot.run(TOKEN)
