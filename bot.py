import discord
from discord.ext import commands
from logic import PokemonLogic
import config

# Pengaturan dasar Bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Inisialisasi logika menggunakan pokemon.db
logic = PokemonLogic()

@bot.event
async def on_ready():
    # [cite_start]Mengganti pesan print sesuai permintaan 
    print(f'Logged in as {bot.user}!')

@bot.command()
async def kuis(ctx):
    quiz_data = logic.get_random_quiz()
    emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣"]
    options_text = "\n".join([f"{emojis[i]} {quiz_data['options'][i]}" for i in range(4)])

    embed = discord.Embed(
        title="🕵️ Tebak Pokemon!",
        description=(
            f"**Petunjuk:**\n"
            f"• Tipe 1: `{quiz_data['type1']}`\n"
            f"• Tipe 2: `{quiz_data['type2']}`\n"
            f"• Generasi: `{quiz_data['gen']}`\n\n"
            f"**Pilih salah satu:**\n{options_text}"
        ),
        color=discord.Color.blue()
    )
    
    msg = await ctx.send(embed=embed)

    for emoji in emojis:
        await msg.add_reaction(emoji)

    def check(reaction, user):
        return user == ctx.author and str(reaction.emoji) in emojis and reaction.message.id == msg.id

    try:
        reaction, user = await bot.wait_for('reaction_add', timeout=20.0, check=check)
        
        selected_index = emojis.index(str(reaction.emoji))
        user_choice = quiz_data['options'][selected_index]

        if user_choice == quiz_data['name']:
            # [cite_start]Mengubah skor menjadi +2 
            new_score = logic.update_score(ctx.author.id, 2)
            await ctx.send(f"✅ **Benar!** Itu adalah **{quiz_data['name']}**.\n(+2 poin | Total Skor: `{new_score}`)")
        else:
            # [cite_start]Mengubah skor menjadi -2 
            new_score = logic.update_score(ctx.author.id, -2)
            await ctx.send(f"❌ **Salah!** Jawabannya adalah **{quiz_data['name']}**.\n(-2 poin | Total Skor: `{new_score}`)")
            
    except:
        await ctx.send(f"⏰ **Waktu habis!** Pokemon misterius itu adalah **{quiz_data['name']}**.")

@bot.command()
async def get_my_score(ctx):
    score = logic.get_user_score(ctx.author.id)
    await ctx.send(f"📊 Halo {ctx.author.mention}, total skor kamu saat ini adalah: `{score}` poin.")

bot.run(config.TOKEN)