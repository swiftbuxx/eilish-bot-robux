from flask import Flask
from threading import Thread
import discord
from discord.ext import commands
import os

# --- MINI-SITE PRA RENDER NÃO DESLIGAR (GRÁTIS) ---
app = Flask('')

@app.route('/')
def home():
    return "Bot online! Saint D'or Market"

def run():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))

def keep_alive():
    t = Thread(target=run)
    t.start()

keep_alive()
# ----------------------------------------------------

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ================= CONFIGURAÇÃO =================
NOME_LOJA = "Saint D’or Market"
ID_CATEGORIA_PAGAMENTO = 1577759156516167690
ID_CATEGORIA_ENTREGA = 1577759226523160597
ID_CANAL_AVALIACAO = 1577757991648624700
ID_CARGO_ATENDENTE = 1577743073264279675
ID_CANAL_TERMOS = 1576338560246620181
ID_CANAL_PRECOS = 1577758089514328104
ID_CANAL_CALCULADORA = 1577757952398331985
ID_CANAL_SUPORTE = 1577758128626208869
SUA_CHAVE_PIX = "2bfc7241-5699-438c-9de5-81f3b931171e"
ACCESS_TOKEN_AUTOMATICO = ""

ticket_espera = {}

TABELA_GAMEPASS = {100: 5.50, 200: 10.00, 300: 14.50, 400: 19.00, 500: 23.50, 600: 28.00, 700: 32.50, 800: 37.00, 900: 41.50, 1000: 46.00}
TABELA_SEM_TAXA = {100: 4.49, 200: 7.98, 300: 11.47, 400: 14.96, 500: 18.45, 600: 21.94, 700: 25.43, 800: 28.92, 900: 32.41, 1000: 35.90}
TABELA_PLUS = {100: 5.90, 200: 11.90, 300: 16.90, 400: 21.90, 500: 26.90, 600: 30.90, 700: 36.90, 800: 40.90, 900: 45.90, 1000: 52.90}

class ModalGamePass(discord.ui.Modal, title="Robux por Game Pass"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            com_taxa = TABELA_GAMEPASS.get(q, q * 0.045 + 1.00)
            sem_taxa = TABELA_SEM_TAXA.get(q, q * 0.0349 + 1.00)
            await interaction.response.send_message(f"🎫 **Robux por Game Pass**\n{q} Robux\n\n✅ **Sem Taxa:** R${sem_taxa:.2f}\n🎫 **Com Taxa:** R${com_taxa:.2f}", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class ModalPluss(discord.ui.Modal, title="Robux via Pluss"):
    qtd = discord.ui.TextInput(label="Quantos Robux?", placeholder="Ex: 100", max_length=6)
    async def on_submit(self, interaction: discord.Interaction):
        try:
            q = int(self.qtd.value)
            total = TABELA_PLUS.get(q, (q / 1000) * 52.90)
            await interaction.response.send_message(f"💠 **Robux via Pluss**\n{q} Robux = **R${total:.2f}**", ephemeral=True)
        except:
            await interaction.response.send_message("Digita só número!", ephemeral=True)

class CalculadoraLayout(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)
        container = discord.ui.Container(accent_color=discord.Color.blue())
        container.add_item(discord.ui.TextDisplay("🧮 **Calculadora de Robux**"))
        container.add_item(discord.ui.TextDisplay("Descubra quanto custa uma quantidade de Robux ou quantos Robux você consegue comprar."))
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay("🔵 **Robux por Game Pass**"))
        container.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte os valores com e sem taxa."))
        btn_pass = discord.ui.Button(label="calcular via pass", emoji="🔵", style=discord.ButtonStyle.secondary, custom_id="btn_gamepass")
        btn_pass.callback = self.btn_gamepass_callback
        container.add_item(discord.ui.ActionRow(btn_pass))
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay("🔵 **Robux via Pluss**"))
        container.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte o valor via Pluss."))
        btn_pluss = discord.ui.Button(label="calcular via pluss", emoji="🔵", style=discord.ButtonStyle.secondary, custom_id="btn_pluss")
        btn_pluss.callback = self.btn_pluss_callback
        container.add_item(discord.ui.ActionRow(btn_pluss))
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay("🌟 Equipe Saint D’or Market | Selecione uma das opções acima para iniciar a simulação"))
        self.add_item(container)
    async def btn_gamepass_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalGamePass())
    async def btn_pluss_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalPluss())

TEXTO_DM_PAGAMENTO = f"""✅ **PAGAMENTO CONFIRMADO - {NOME_LOJA}**

Olá! Seu pagamento foi confirmado com sucesso! 🎉

Seu ticket de entrega já foi aberto!
Corre lá no servidor que um moderador já vai entregar seus Robux.

Obrigado por comprar na {NOME_LOJA}! ❤️"""

TEXTO_ENTREGA_MINI = """🎁 **Pagamento confirmado!**

Aguarde um moderador pagar seus Robux...
Ele já foi avisado e já já te atende!

Não saia do ticket, por favor! 🙏"""

class ViewPagamento(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Pegar Ticket", emoji="🙋", style=discord.ButtonStyle.primary, custom_id="pegar_pag")
    async def pegar(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo = interaction.guild.get_role(ID_CARGO_ATENDENTE)
        if cargo not in interaction.user.roles:
            await interaction.response.send_message("❌ Só atendente pode pegar!", ephemeral=True)
            return
        await interaction.response.send_message(f"✅ Ticket assumido por {interaction.user.mention}")
    @discord.ui.button(label="Confirmar Pagamento", emoji="✅", style=discord.ButtonStyle.success, custom_id="confirmar_pag")
    async def confirmar(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo = interaction.guild.get_role(ID_CARGO_ATENDENTE)
        if cargo not in interaction.user.roles:
            await interaction.response.send_message("❌ Só atendente pode confirmar!", ephemeral=True)
            return
        await abrir_ticket_entrega_espera(interaction)
    @discord.ui.button(label="Fechar Ticket", emoji="🔒", style=discord.ButtonStyle.danger, custom_id="fechar_pag")
    async def fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        nome_pag = interaction.channel.name
        if nome_pag in ticket_espera:
            canal_entrega = interaction.guild.get_channel(ticket_espera[nome_pag])
            if canal_entrega:
                await canal_entrega.delete()
            del ticket_espera[nome_pag]
        await interaction.channel.delete()

async def abrir_ticket_entrega_espera(interaction):
    nome_pag = interaction.channel.name
    nome_cliente = nome_pag.replace("pagamento-", "")
    cliente = discord.utils.get(interaction.guild.members, name=nome_cliente)
    canal_entrega_id = ticket_espera.get(nome_pag)
    canal_entrega = interaction.guild.get_channel(canal_entrega_id) if canal_entrega_id else None
    if canal_entrega and cliente:
        await canal_entrega.set_permissions(cliente, read_messages=True, send_messages=True)
        await canal_entrega.send(f"{TEXTO_ENTREGA_MINI}\n\nCliente: {cliente.mention}\nAtendente: {interaction.user.mention}", view=ViewEntrega())
        try:
            await cliente.send(TEXTO_DM_PAGAMENTO)
            await canal_entrega.send(f"📩 DM enviada pra {cliente.mention} avisando que o pagamento foi confirmado!")
        except:
            await canal_entrega.send(f"⚠️ Não consegui mandar DM pra {cliente.mention}, ela deve estar com a DM fechada. Mas o pagamento foi confirmado aqui mesmo!")
        if nome_pag in ticket_espera:
            del ticket_espera[nome_pag]
    await interaction.channel.delete()

class ViewTermos(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Li os Termos - Receber Chave Pix", emoji="✅", style=discord.ButtonStyle.success, custom_id="receber_pix")
    async def receber_pix(self, interaction: discord.Interaction, button: discord.ui.Button):
        button.disabled = True
        button.label = "Termos Confirmados ✅"
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"""✅ {interaction.user.mention} confirmou os termos!

💰 **PAGAMENTO VIA PIX**
**Chave:** `{SUA_CHAVE_PIX}`

1. Copie a chave
2. Faça o Pix
3. Clique em **Já Paguei** ou envie o comprovante
""", view=ViewJaPaguei())

class ViewJaPaguei(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Já Paguei - Verificar Pagamento", emoji="🔍", style=discord.ButtonStyle.primary, custom_id="ja_paguei")
    async def ja_paguei(self, interaction: discord.Interaction, button: discord.ui.Button):
        if ACCESS_TOKEN_AUTOMATICO == "":
            await interaction.response.send_message("⏳ Aguardando atendente confirmar seu pagamento!")
            return
        await interaction.response.send_message("🔍 Verificando pagamento automático...", ephemeral=True)

class ViewEntrega(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Pegar Ticket", emoji="🙋", style=discord.ButtonStyle.primary, custom_id="pegar_ent")
    async def pegar(self, interaction: discord.Interaction, button: discord.ui.Button):
        cargo = interaction.guild.get_role(ID_CARGO_ATENDENTE)
        if cargo not in interaction.user.roles:
            await interaction.response.send_message("❌ Só atendente pode pegar!", ephemeral=True)
            return
        await interaction.response.send_message(f"✅ Entrega assumida por {interaction.user.mention}")
    @discord.ui.button(label="Fechar Ticket", emoji="🔒", style=discord.ButtonStyle.danger, custom_id="fechar_ent")
    async def fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Fechando e mandando avaliação...")
        canal_av = bot.get_channel(ID_CANAL_AVALIACAO)
        if canal_av:
            msg = await canal_av.send(f"🥑 Nova avaliação da loja! Deixe seu 🥑 pra {NOME_LOJA}!")
            await msg.add_reaction("🥑")
        await interaction.channel.delete()

class PainelCompreAqui(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    async def criar_ticket(self, interaction: discord.Interaction, escolha: str):
        guild = interaction.guild
        categoria_pag = discord.utils.get(guild.categories, id=ID_CATEGORIA_PAGAMENTO)
        categoria_ent = discord.utils.get(guild.categories, id=ID_CATEGORIA_ENTREGA)
        cargo_at = guild.get_role(ID_CARGO_ATENDENTE)
        overwrites_pag = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True), cargo_at: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        canal_pag = await guild.create_text_channel(f"pagamento-{interaction.user.name}", category=categoria_pag, overwrites=overwrites_pag)
        overwrites_ent = {guild.default_role: discord.PermissionOverwrite(read_messages=False), cargo_at: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        canal_ent = await guild.create_text_channel(f"entrega-{interaction.user.name}", category=categoria_ent, overwrites=overwrites_ent)
        await canal_ent.send(f"⏳ **Ticket de entrega em espera**\nCliente: {interaction.user.mention}\nProduto: **{escolha}**\nStatus: Aguardando confirmação de pagamento...")
        ticket_espera[canal_pag.name] = canal_ent.id
        await canal_pag.send(f"""Olá {interaction.user.mention}! 👋 Bem-vindo à **{NOME_LOJA}**

Você escolheu: **{escolha}**

⚠️ **ANTES DO PAGAMENTO, CONFIRME NOSSA POLÍTICA DE COMPRAS**
Leia em <#{ID_CANAL_TERMOS}>

Ao clicar abaixo, você confirma que está ciente dos termos.
""", view=ViewTermos())
        await interaction.response.send_message(f"Ticket criado! {canal_pag.mention}\nProduto: **{escolha}**", ephemeral=True)
    @discord.ui.button(label="Game Pass", emoji="🎫", style=discord.ButtonStyle.primary, custom_id="btn_gamepass_compra")
    async def btn_gamepass(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.criar_ticket(interaction, "Game Pass")
    @discord.ui.button(label="Robux Pluss", emoji="💠", style=discord.ButtonStyle.success, custom_id="btn_pluss_compra")
    async def btn_pluss(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.criar_ticket(interaction, "Robux Pluss")

@bot.command()
async def compreaqui(ctx):
    embed = discord.Embed(title="TICKET DE COMPRA", description=f"""📌 Os Robux serão entregues o mais rápido possível, após a sua compra!

- **Como Comprar:**
➔ Clique no produto que deseja.
➔ Aguarde um atendente entrar em contato com você no chat do ticket criado.

- Veja <#{ID_CANAL_PRECOS}> para ver a tabela completa.
- Use <#{ID_CANAL_CALCULADORA}> para calcular valores de Robux.
- Em caso de dúvidas ou bugs, entre em contato com <#{ID_CANAL_SUPORTE}>

🛒 Para estar criando um ticket, basta clicar em um dos botões abaixo.
""", color=discord.Color.red())
    embed.set_footer(text=f"{NOME_LOJA} | Saint D’or Market")
    await ctx.send(embed=embed, view=PainelCompreAqui())

class PainelCompra(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Comprar Robux", emoji="🛒", style=discord.ButtonStyle.success, custom_id="abrir_pag")
    async def abrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        categoria_pag = discord.utils.get(guild.categories, id=ID_CATEGORIA_PAGAMENTO)
        categoria_ent = discord.utils.get(guild.categories, id=ID_CATEGORIA_ENTREGA)
        cargo_at = guild.get_role(ID_CARGO_ATENDENTE)
        overwrites_pag = {guild.default_role: discord.PermissionOverwrite(read_messages=False), interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True), cargo_at: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        canal_pag = await guild.create_text_channel(f"pagamento-{interaction.user.name}", category=categoria_pag, overwrites=overwrites_pag)
        overwrites_ent = {guild.default_role: discord.PermissionOverwrite(read_messages=False), cargo_at: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        canal_ent = await guild.create_text_channel(f"entrega-{interaction.user.name}", category=categoria_ent, overwrites=overwrites_ent)
        await canal_ent.send(f"⏳ **Ticket de entrega em espera**\nCliente: {interaction.user.mention}\nStatus: Aguardando confirmação de pagamento...")
        ticket_espera[canal_pag.name] = canal_ent.id
        await canal_pag.send(f"""Olá {interaction.user.mention}! 👋 Bem-vindo à **{NOME_LOJA}**

⚠️ **ANTES DO PAGAMENTO, CONFIRME NOSSA POLÍTICA DE COMPRAS**
Leia em <#{ID_CANAL_TERMOS}>

Ao clicar abaixo, você confirma que está ciente dos termos.
""", view=ViewTermos())
        await interaction.response.send_message(f"Ticket criado! {canal_pag.mention}", ephemeral=True)
    @discord.ui.button(label="Calculadora", emoji="🧮", style=discord.ButtonStyle.secondary, custom_id="calc_painel")
    async def calc_painel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(view=CalculadoraLayout(), ephemeral=True)

@bot.tree.command(name="termos", description="Envia os Termos e Condições de Compra da loja")
async def termos(interaction: discord.Interaction):
    embed = discord.Embed(
        title="TERMOS E CONDIÇÕES DE COMPRA",
        description="""Ao realizar uma compra em nossa loja, o cliente declara estar ciente e de acordo com todas as condições abaixo.

**1. Política de reembolso:** Nossa loja não realiza reembolsos automaticamente após a confirmação do pagamento via PIX. Toda solicitação será analisada individualmente. O reembolso poderá ser aprovado em situações excepcionais, como quando o pedido não puder ser entregue por responsabilidade da loja ou quando ocorrer algum problema comprovado durante a compra. Caso o reembolso seja aprovado, será aplicada uma retenção de 40% sobre o valor pago, com devolução dos 60% restantes, respeitando os direitos legais do consumidor. A simples desistência da compra ou a impaciência durante o prazo de entrega não garantem a aprovação do reembolso.

**2. Prazo de entrega:** As compras podem levar até 2 dias para serem entregues, dependendo da disponibilidade e do processamento do pedido.

**3. Compras por Gamepass:** As compras realizadas por meio de Gamepass podem levar até 7 dias para que os Robux sejam creditados. Esse prazo também pode ser afetado pelo tempo necessário para que o entregador realize o pagamento da Gamepass.

**4. Paciência e compreensão:** Solicitamos que todos os clientes tenham paciência e aguardem os prazos estabelecidos para que os Robux sejam devidamente entregues. Agradecemos pela compreensão durante todo o processo.

Ao finalizar uma compra, o cliente confirma que leu e compreendeu os termos e condições apresentados.

**Agradecemos pela preferência e pela confiança em nossa loja!**""",
        color=discord.Color.red()
    )
    embed.set_footer(text=f"{NOME_LOJA} | Saint D’or Market")
    await interaction.response.send_message(embed=embed)

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Comandos slash sincronizados: {len(synced)}")
    except Exception as e:
        print(f"Erro ao sincronizar: {e}")
    bot.add_view(PainelCompra())
    bot.add_view(PainelCompreAqui())
    bot.add_view(ViewPagamento())
    bot.add_view(ViewTermos())
    bot.add_view(ViewJaPaguei())
    bot.add_view(ViewEntrega())
    bot.add_view(CalculadoraLayout())

@bot.event
async def on_message(message):
    if message.author.bot:
        await bot.process_commands(message)
        return
    if message.channel.id == ID_CANAL_AVALIACAO:
        try:
            await message.add_reaction("🥑")
        except:
            pass
    await bot.process_commands(message)

@bot.command()
async def painel(ctx):
    await ctx.send(f"**{NOME_LOJA} | Compre seus Robux**\nClique abaixo para comprar ou calcular:", view=PainelCompra())

@bot.command()
async def calculadora(ctx):
    await ctx.send(view=CalculadoraLayout())

@bot.command()
async def calc(ctx, *, conta: str):
    try:
        resultado = eval(conta, {"__builtins__": {}}, {})
        await ctx.send(f"🧮 `{conta} = {resultado}`")
    except:
        await ctx.send("❌ Não consegui calcular. Tenta: `!calc 1000 * 2`")

bot.run(os.getenv("TOKEN"))
