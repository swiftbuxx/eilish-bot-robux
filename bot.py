import os
import discord
from discord.ext import commands
from flask import Flask
from threading import Thread

# ===== CONFIG =====
TOKEN = os.environ.get("DISCORD_TOKEN")
PREFIX = "!"
PRETO = 0x000000

ID_CANAL_REGRAS = 158036... # coloque aqui se quiser, ou deixe o setup mandar no canal que você digitar !setup
ID_TICKET_ABRIR = 1580366881716576348 # id do emoji de ticket, não do canal
ID_ATENDIMENTO = 0 # ID do canal de atendimento - troque pelo seu
ID_ATENDENTE = 0 # ID do cargo atendente - troque pelo seu
ID_CLIENTE = 0 # ID do cargo cliente - troque pelo seu
ID_CARGO_TICKET = 0

CHAVE_PIX_PADRAO = "2bfc7241-5699-438c-9de5-81f3b931171e"
QR_CODE_URL = "https://i.imgur.com/SEU_QR_AQUI.png"

# Emojis regras
N1 = "<:1saint:1580404538697981952>"
N2 = "<:2saint:1580416314411851867>"
N3 = "<:3saint:1580416367482638386>"
N4 = "<:4saint:1580416422750982255>"
N5 = "<:5saint:1580416529873510542>"
N6 = "<:6saint:1580416572630237274>"
N7 = "<:7saint:1580416614321496064>"
N8 = "<:8saint:1580416657732673628>"
N9 = "<:9saint:1580416696634839150>"
EMOJI_TICKET = "<:ticket:1580417366867845321>"
EMOJI_PIX = "<:comprapix:1580366881716576348>"

# ===== FLASK - ARRUMADO PRA PORTA DO RENDER =====
app = Flask('')

@app.route('/')
def home():
    return "Bot SD MARKET online!"

def run():
    # Render escolhe a porta, não pode ser 8080 fixo
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ===== BOT =====
intents = discord.Intents.all()
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# Guarda quem assumiu cada ticket
atendimento_assumido = {}
info_ticket = {}

def is_equipe(ctx):
    return discord.utils.get(ctx.author.roles, id=ID_ATENDENTE) is not None or ctx.author.guild_permissions.administrator

# ===== VIEW ATENDIMENTO - 2 BOTÕES SEM LOOP =====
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
            await interaction.response.send_message(f"❌ Esse ticket já foi assumido por <@{ja_assumido}>!\nSe ele quiser passar, ele clica em **Passar Atendimento**.", ephemeral=True)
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
        await interaction.response.send_message(f"✅ Você assumiu o atendimento!", ephemeral=True)

    @discord.ui.button(label="Passar Atendimento", style=discord.ButtonStyle.danger, custom_id="btn_passar_atendimento")
    async def passar(self, interaction: discord.Interaction, button: discord.ui.Button):
        msg_id = interaction.message.id
        ja_assumido = atendimento_assumido.get(msg_id)

        if not ja_assumido:
            await interaction.response.send_message("Ninguém assumiu esse ticket ainda!", ephemeral=True)
            return

        if ja_assumido != interaction.user.id and not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(f"Só quem assumiu (<@{ja_assumido}>) ou um ADM pode passar esse atendimento!", ephemeral=True)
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
        await interaction.response.send_message(f"✅ Você passou o atendimento! Agora outro atendente pode assumir.", ephemeral=True)

# ===== VIEW PIX =====
class ViewPixCopiar(discord.ui.View):
    def __init__(self, chave_pix):
        super().__init__(timeout=None)
        self.chave_pix = chave_pix
    @discord.ui.button(label="Copiar Chave PIX", style=discord.ButtonStyle.primary, emoji=EMOJI_PIX, custom_id="btn_copiar_pix")
    async def copiar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"Aqui está sua chave PIX, é só copiar:\n```{self.chave_pix}```", ephemeral=True)

@bot.command(name="pix")
async def cmd_pix(ctx, membro: discord.Member = None, *, chave_pix=None):
    try: await ctx.message.delete()
    except: pass
    if not is_equipe(ctx):
        await ctx.send("So a equipe pode usar!", delete_after=5)
        return
    if membro is None:
        membro = ctx.author
    if chave_pix is None:
        chave_pix = CHAVE_PIX_PADRAO
    embed = discord.Embed(
        title="PAGAMENTO VIA PIX | SD MARKET",
        description=f"Olá, **{membro.mention}**! Para concluir seu pedido, realize o pagamento pelos dados abaixo:\n\n**Nome:** Marcos Vinicios\n**Banco:** Mercado Pago\n**Chave PIX:** `{chave_pix}`\n\n**Após o pagamento, envie o comprovante neste ticket e aguarde a confirmação de um atendente.**\n\n✦ **SD MARKET — Sua confiança, nossa prioridade.**",
        color=PRETO
    )
    embed.set_image(url=QR_CODE_URL)
    embed.set_thumbnail(url=membro.display_avatar.url)
    embed.set_footer(text="SD MARKET • Clique em Copiar Chave PIX para copiar")
    await ctx.send(embed=embed, view=ViewPixCopiar(chave_pix))

# ===== MODAL TICKET =====
class ModalTicket(discord.ui.Modal, title="Abrir Ticket | SD MARKET"):
    nick = discord.ui.TextInput(label="Seu nick no jogo", placeholder="Ex: gab", required=True)
    quantidade = discord.ui.TextInput(label="Quantidade de Robux", placeholder="Ex: 1000", required=True)
    metodo = discord.ui.TextInput(label="Método de pagamento", placeholder="Ex: PIX", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }
        # Adiciona cargo atendente se configurado
        if ID_ATENDENTE != 0:
            cargo = guild.get_role(ID_ATENDENTE)
            if cargo:
                overwrites[cargo] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)

        canal = await guild.create_text_channel(f"ticket-{interaction.user.name}", overwrites=overwrites)
        info_ticket[canal.id] = interaction.user.id

        embed_cliente = discord.Embed(title="TICKET CRIADO | SD MARKET", description=f"Olá {interaction.user.mention}, seu ticket foi criado!\n\n➤ **Nick:** {self.nick.value}\n➤ **Qtd:** {self.quantidade.value}\n➤ **Método:** {self.metodo.value}\n\nAguarde um atendente, ele já vai te atender!\n\n──── ✦\nSD MARKET", color=PRETO)
        await canal.send(embed=embed_cliente)
        await interaction.response.send_message(f"Ticket criado: {canal.mention}", ephemeral=True)

        canal_atend = bot.get_channel(ID_ATENDIMENTO) if ID_ATENDIMENTO != 0 else None
        if canal_atend:
            embed_atend = discord.Embed(title="TICKET ABERTO | SD MARKET", description=f"✦ Ticket aberto - aguardando atendimento.\n\n➤ **Cliente:** {interaction.user.mention}\n➤ **Nick:** {self.nick.value}\n➤ **Ticket:** {canal.mention}\n➤ **Qtd:** {self.quantidade.value} | **Método:** {self.metodo.value}\n\n──── ✦\nSD MARKET", color=PRETO)
            embed_atend.set_thumbnail(url=interaction.user.display_avatar.url)
            await canal_atend.send(embed=embed_atend, view=ViewAtendimento())

class ViewAbrirTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Abrir Ticket", style=discord.ButtonStyle.primary, emoji=EMOJI_TICKET, custom_id="btn_abrir_ticket")
    async def abrir(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalTicket())

# ===== SETUP =====
@bot.command(name="setup")
async def setup(ctx):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Só ADM!", delete_after=5)
        return
    try: await ctx.message.delete()
    except: pass

    # Painel Ticket
    embed_ticket = discord.Embed(title="ATENDIMENTO | SD MARKET", description="✦ Precisa de ajuda ou quer comprar?\n\nClique no botão abaixo para abrir um ticket e falar com nossa equipe.\n\n──── ✦\nSD MARKET\nSua confiança, nossa prioridade.", color=PRETO)
    await ctx.send(embed=embed_ticket, view=ViewAbrirTicket())

    # Regras
    regras = f"""✦ REGRAS OFICIAIS | SD MARKET
Seja muito bem-vindo(a) à SD MARKET!

Para garantir um ambiente seguro, respeitoso e organizado, estabelecemos algumas diretrizes que devem ser respeitadas por todos os membros. A permanência em nosso servidor representa a concordância com as regras descritas abaixo.

────── ✦ ──────

{N1} 01. Respeito e Convivência

Todos os membros devem manter uma postura respeitosa e cordial dentro do servidor. Não serão tolerados comportamentos ofensivos, discriminação, racismo, homofobia, xenofobia, ameaças, provocações ou qualquer manifestação de preconceito e discurso de ódio.

{N2} 02. Privacidade e Segurança

A privacidade de todos deve ser respeitada. É expressamente proibido divulgar, compartilhar ou expor informações pessoais de terceiros sem autorização. Qualquer tentativa de vazamento de dados, exposição ou violação de privacidade poderá resultar em banimento imediato.

{N3} 03. Conteúdo Impróprio

Não será permitido o envio ou compartilhamento de conteúdos sexuais, explícitos, violentos ou inadequados. Essa restrição se aplica a mensagens, imagens, vídeos, nomes de usuário, apelidos e fotos de perfil, independentemente do canal utilizado.

{N4} 04. Organização dos Canais

Cada canal possui uma finalidade específica e deve ser utilizado corretamente. Não serão permitidos spam, flood, mensagens repetitivas ou qualquer comportamento que prejudique a organização do servidor. Dúvidas, solicitações e assuntos relacionados às compras devem ser direcionados aos canais apropriados.

{N5} 05. Divulgação e Publicidade

É proibida a divulgação de lojas, servidores, comunidades, produtos ou serviços externos sem autorização prévia da administração. O compartilhamento de convites, propagandas ou mensagens promocionais não autorizadas poderá resultar na remoção do conteúdo e na aplicação de penalidades.

{N6} 06. Compras e Responsabilidades

Todas as compras realizadas na SD MARKET estão sujeitas aos Termos de Compra estabelecidos pela loja. É responsabilidade do cliente ler e compreender as condições antes de realizar qualquer pagamento. Para evitar problemas, todas as negociações devem ocorrer pelos canais oficiais da loja. Em caso de dúvidas, atrasos ou dificuldades relacionadas a um pedido, o cliente deverá entrar em contato com a equipe por meio do suporte oficial.

{N7} 07. Conduta com a Equipe

Todos os membros devem respeitar os administradores, moderadores e demais integrantes da equipe. Orientações da administração devem ser seguidas, e qualquer problema deverá ser comunicado de maneira educada e pelos canais adequados. É proibido se passar por integrantes da equipe ou utilizar indevidamente seus nomes e cargos.

{N8} 08. Diretrizes do Discord

Todos os participantes devem cumprir os Termos de Serviço e as Diretrizes da Comunidade do Discord. A idade mínima exigida para utilizar a plataforma no Brasil é de 13 anos, respeitadas as demais exigências aplicáveis.

{N9} 09. Penalidades e Medidas Disciplinares

O descumprimento de qualquer regra poderá resultar em advertência, silenciamento temporário (mute), expulsão do servidor (kick) ou banimento. A penalidade será determinada pela administração de acordo com a gravidade da infração, podendo casos mais sérios resultar em banimento imediato, sem necessidade de aviso prévio.

────── ✦ ──────

CONSIDERAÇÕES FINAIS

A administração da SD MARKET reserva-se o direito de analisar situações não previstas nestas regras e aplicar as medidas necessárias para preservar a segurança, a organização e o bom funcionamento da comunidade.

As regras poderão ser atualizadas a qualquer momento, sendo responsabilidade de cada membro acompanhar possíveis alterações.

SD MARKET
Sua confiança, nossa prioridade."""

    embed_regras = discord.Embed(title="✦ REGRAS OFICIAIS | SD MARKET", description=regras, color=PRETO)
    await ctx.send(embed=embed_regras)

@bot.event
async def on_ready():
    print(f"Bot SD MARKET online! Logado como {bot.user}")
    bot.add_view(ViewAbrirTicket())
    bot.add_view(ViewAtendimento())
    bot.add_view(ViewPixCopiar(CHAVE_PIX_PADRAO))

keep_alive()
bot.run(TOKEN)
