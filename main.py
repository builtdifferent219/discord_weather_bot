# Save as: main.py

import discord
from discord.ext import commands
import config
import weather
import math

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
bot.remove_command('help')  # Disable default help command

# Master list of commands and their usage/descriptions
COMMAND_LIST = [
    ("!weather [<city>]", "Get current real-time weather for a location."),
    ("!forecast [<city>]", "Get today's detailed hourly forecast."),
    ("!forecast <days> [<city>]", "Get a multi-day weather forecast (up to 5 days)."),
    ("!help", "Display available bot commands.")
]


def format_error_message(status_code: int, city: str) -> str:
    """Translates raw HTTP status codes into clear explanations for Discord users."""
    if status_code == 404:
        return f"❌ **Location Not Found (Error 404):** Could not find weather data for `[{city}]`. Please check your spelling or try including the country (e.g. `!weather [London, Canada]`)."
    elif status_code == 401:
        return f"⚠️ **Authentication Failed (Error 401):** Invalid API key. Please verify your OpenWeather API key configuration."
    elif status_code == 429:
        return f"⏳ **Rate Limited (Error 429):** Too many requests are being sent to the weather API! Please wait a moment and try again."
    else:
        return f"💥 **Server Error (Error {status_code}):** The weather service is currently unreachable or down. Please try again later."


def build_help_embed() -> discord.Embed:
    """Creates a standardized help embed for startup and !help command."""
    embed = discord.Embed(
        title="🤖 Weather Bot - Command List",
        description="The bot is online! Here are the available commands you can run:",
        color=0x3498db
    )

    for cmd, desc in COMMAND_LIST:
        embed.add_field(
            name=f"`{cmd}`",
            value=desc,
            inline=False
        )

    embed.set_footer(text="Tip: Use toggle buttons under weather messages to switch between °C and °F!")
    return embed


class UnitToggleView(discord.ui.View):
    def __init__(self, city: str, days: int = 1, is_forecast: bool = False):
        super().__init__(timeout=180)
        self.city = city
        self.days = days
        self.is_forecast = is_forecast

    @discord.ui.button(label="Switch to °F", style=discord.ButtonStyle.primary, custom_id="toggle_f")
    async def toggle_fahrenheit(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()

        if self.is_forecast:
            data = weather.fetch_forecast_data(self.city, days=self.days, units="imperial")
            embed = build_forecast_embed(data)
        else:
            data = weather.fetch_weather_data(self.city, units="imperial")
            embed = build_weather_embed(data)

        button.disabled = True
        self.children[1].disabled = False
        await interaction.edit_original_response(embed=embed, view=self)

    @discord.ui.button(label="Switch to °C", style=discord.ButtonStyle.secondary, custom_id="toggle_c", disabled=True)
    async def toggle_celsius(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()

        if self.is_forecast:
            data = weather.fetch_forecast_data(self.city, days=self.days, units="metric")
            embed = build_forecast_embed(data)
        else:
            data = weather.fetch_weather_data(self.city, units="metric")
            embed = build_weather_embed(data)

        button.disabled = True
        self.children[0].disabled = False
        await interaction.edit_original_response(embed=embed, view=self)


def build_weather_embed(data: dict) -> discord.Embed:
    embed = discord.Embed(
        title=f"🌡️ Weather in [{data['city']}, {data['country']}]",
        color=0x3498db
    )
    embed.add_field(name="Temperature", value=f"**{data['temp']} {data['unit_symbol']}**", inline=True)
    embed.add_field(name="Feels Like", value=f"{data['feels_like']} {data['unit_symbol']}", inline=True)
    embed.add_field(name="Humidity", value=f"{data['humidity']}%", inline=True)
    embed.add_field(name="Condition", value=data['description'], inline=False)

    if data['alerts']:
        embed.add_field(name="⚠️ Weather Alerts", value="\n".join(data['alerts']), inline=False)

    embed.set_thumbnail(url=data['icon_url'])
    if data['forecast_image']:
        embed.set_image(url=data['forecast_image'])

    return embed


def build_forecast_embed(data: dict) -> discord.Embed:
    title_prefix = "⏰ Detailed Today Forecast" if data['is_single_day'] else "🗓️ Multi-Day Forecast"
    embed = discord.Embed(
        title=f"{title_prefix} for [{data['city']}, {data['country']}]",
        color=0x2ecc71
    )

    for item in data['forecasts']:
        field_value = (
            f"**Condition:** {item['description']}\n"
            f"**Temp:** {item['temp']}{data['unit']} (Feels like: {item['feels_like']}{data['unit']})\n"
            f"**Humidity:** {item['humidity']}%"
        )
        embed.add_field(name=item['label'], value=field_value, inline=data['is_single_day'])

    if data['forecast_image']:
        embed.set_image(url=data['forecast_image'])

    return embed


@bot.event
async def on_ready():
    print(f"🚀 {bot.user.name} IS ONLINE!")

    # Sends the command list directly to Discord on startup
    embed = build_help_embed()

    for guild in bot.guilds:
        # Find the first channel where the bot has permission to send messages
        for channel in guild.text_channels:
            if channel.permissions_for(guild.me).send_messages:
                await channel.send(embed=embed)
                break  # Stops after sending it to the first valid channel in the server


@bot.command(name='weather')
async def get_weather(ctx, *, city: str):
    print(f"🔍 [LOG] {ctx.author} requested real-time weather for: '{city}'")
    data = weather.fetch_weather_data(city)

    if data['success']:
        embed = build_weather_embed(data)
        view = UnitToggleView(city=city, is_forecast=False)
        await ctx.send(embed=embed, view=view)
    else:
        error_msg = format_error_message(data['status_code'], city)
        await ctx.send(error_msg)


@bot.command(name='forecast')
async def get_forecast(ctx, *, args: str = None):
    print(f"🗓️ [LOG] {ctx.author} requested forecast for input: '{args}'")

    if not args:
        await ctx.send("❌ Please provide a city! Example: `!forecast [London]` or `!forecast 3 [Paris]`")
        return

    split_args = args.split(" ", 1)
    days = 1
    city = args

    try:
        # Check if the first word is a number (integer or decimal like 2.5)
        parsed_days = float(split_args[0])

        # Standard rounding: forces .5 to always round UP (e.g., 2.5 becomes 3)
        days = math.floor(parsed_days + 0.5)

        if len(split_args) > 1:
            city = split_args[1]
        else:
            await ctx.send("❌ Please provide a city name after the number of days! Example: `!forecast 3 [Paris]`")
            return
    except ValueError:
        # The first argument wasn't a number (e.g. !forecast London), so keep default days=1
        days = 1
        city = args

    # Checks if requested days exceed maximum allowed limit of 5
    if days > 5:
        await ctx.send(
            f"⚠️ **Note:** The maximum forecast limit is **5 days**. Showing the 5-day forecast for `[{city}]` instead!")
        days = 5

    data = weather.fetch_forecast_data(city, days=days)

    if data['success']:
        embed = build_forecast_embed(data)
        view = UnitToggleView(city=city, days=days, is_forecast=True)
        await ctx.send(embed=embed, view=view)
    else:
        error_msg = format_error_message(data['status_code'], city)
        await ctx.send(error_msg)


@bot.command(name='help')
async def custom_help(ctx):
    """Sends the command list when !help is run."""
    embed = build_help_embed()
    await ctx.send(embed=embed)


if __name__ == "__main__":
    bot.run(config.DISCORD_TOKEN)