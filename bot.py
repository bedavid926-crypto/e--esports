
import os
import discord
from discord.ext import commands
from discord import app_commands

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("A variável DISCORD_TOKEN não foi configurada.")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


class FecharTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Fechar atendimento",
        emoji="🔒",
        style=discord.ButtonStyle.danger,
        custom_id="loja_fechar"
    )
    async def fechar(self, interaction: discord.Interaction, button):
        await interaction.response.send_message(
            "🔒 Atendimento encerrado.",
            ephemeral=True
        )
        await interaction.channel.delete()


class Produtos(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def criar_ticket(self, interaction, produto):
        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild

        try:
            # Buscar o membro do próprio bot
            bot_member = guild.me
            if bot_member is None:
                bot_member = await guild.fetch_member(bot.user.id)

            # Buscar o dono do servidor
            dono = guild.get_member(guild.owner_id)
            if dono is None:
                dono = await guild.fetch_member(guild.owner_id)

            nome = (
                f"{produto}-{interaction.user.name}"
                .lower()
                .replace(" ", "-")[:90]
            )

            permissoes = {
                guild.default_role: discord.PermissionOverwrite(
                    view_channel=False
                ),

                interaction.user: discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True
                ),

                bot_member: discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                    manage_channels=True
                ),

                dono: discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True
                )
            }

            categoria = interaction.channel.category

            canal = await guild.create_text_channel(
                name=nome,
                category=categoria,
                overwrites=permissoes
            )

            await canal.send(
                f"👋 Olá, {interaction.user.mention}!\n\n"
                f"🛒 Produto solicitado: **{produto}**\n\n"
                "Aguarde o atendimento do DONO da loja.",
                view=FecharTicket()
            )

            await interaction.followup.send(
                f"✅ Atendimento criado: {canal.mention}",
                ephemeral=True
            )

        except discord.Forbidden:
            await interaction.followup.send(
                "❌ Não tenho permissão para criar o canal. "
                "Verifique minha permissão de Gerenciar canais.",
                ephemeral=True
            )

        except Exception as erro:
            print(f"Erro ao criar atendimento: {erro}")
            await interaction.followup.send(
                "❌ Não consegui criar o atendimento. "
                "Avise o administrador.",
                ephemeral=True
            )

    @discord.ui.button(
        label="Solicitar produto",
        emoji="🛍️",
        style=discord.ButtonStyle.primary,
        custom_id="loja_solicitar"
    )
    async def solicitar(self, interaction, button):
        await self.criar_ticket(interaction, "solicitar-produto")

    @discord.ui.button(
        label="Fandex",
        emoji="🎮",
        style=discord.ButtonStyle.primary,
        custom_id="loja_fandex"
    )
    async def fandex(self, interaction, button):
        await self.criar_ticket(interaction, "fandex")

    @discord.ui.button(
        label="Fanx",
        emoji="⚡",
        style=discord.ButtonStyle.primary,
        custom_id="loja_fanx"
    )
    async def fanx(self, interaction, button):
        await self.criar_ticket(interaction, "fanx")

    @discord.ui.button(
        label="Boneco lento Android",
        emoji="🐌",
        style=discord.ButtonStyle.primary,
        custom_id="loja_android"
    )
    async def android(self, interaction, button):
        await self.criar_ticket(interaction, "boneco-android")


@bot.event
async def on_ready():
    if not getattr(bot, "views_registradas", False):
        bot.add_view(Produtos())
        bot.add_view(FecharTicket())
        bot.views_registradas = True

    await bot.tree.sync()
    print(f"✅ Bot conectado: {bot.user}")


@bot.tree.command(
    name="painel",
    description="Enviar o painel de produtos da LOJA E-SPORTS"
)
@app_commands.checks.has_permissions(administrator=True)
async def painel(interaction: discord.Interaction):
    await interaction.response.send_message(
        "🔥 **LOJA E-SPORTS**\n"
        "Escolha abaixo o produto que deseja solicitar!",
        view=Produtos()
    )


bot.run(TOKEN)
