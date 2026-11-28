# ===== CALCULADORA AZUL ESCURO =====
class CalculadoraLayout(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)
        c = discord.ui.Container(accent_color=discord.Color.from_rgb(0, 0, 139)) # AZUL ESCURO
        c.add_item(discord.ui.TextDisplay("🧮 **Calculadora de Robux**"))
        c.add_item(discord.ui.TextDisplay("Descubra quanto custa uma quantidade de Robux ou quantos Robux você consegue comprar."))
        c.add_item(discord.ui.Separator())
        c.add_item(discord.ui.TextDisplay("🔵 **Robux por Game Pass**"))
        c.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte os valores com e sem taxa."))
        btn1 = discord.ui.Button(label="calcular via pass", style=discord.ButtonStyle.secondary, emoji="🔵", custom_id="btn_pass")
        btn1.callback = self.btn_pass_callback
        c.add_item(discord.ui.ActionRow(btn1))
        c.add_item(discord.ui.Separator())
        c.add_item(discord.ui.TextDisplay("🔵 **Robux via Pluss**"))
        c.add_item(discord.ui.TextDisplay("Informe a quantidade de Robux desejada e consulte o valor via Pluss."))
        btn2 = discord.ui.Button(label="calcular via pluss", style=discord.ButtonStyle.secondary, emoji="🔵", custom_id="btn_pluss")
        btn2.callback = self.btn_pluss_callback
        c.add_item(discord.ui.ActionRow(btn2))
        c.add_item(discord.ui.Separator())
        c.add_item(discord.ui.TextDisplay("🌟 Equipe anoky'ai market | Selecione uma das opções acima para iniciar a simulação"))
        self.add_item(c)

    async def btn_pass_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalGamePass())
    async def btn_pluss_callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ModalPluss())
