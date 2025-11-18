import discord
from discord.ext import commands
from discord.ui import Button, View
import asyncio

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

class VerifyButton(View):
    def __init__(self):
        super().__init__(timeout=None)  # No timeout
    
    @discord.ui.button(label="✅ Verify", style=discord.ButtonStyle.green, custom_id="verify_button")
    async def verify(self, interaction: discord.Interaction, button: Button):
        # Get the vouch role
        vouch_role = discord.utils.get(interaction.guild.roles, name="vouch")
        
        if not vouch_role:
            await interaction.response.send_message("❌ Vouch role not found! Please contact an admin.", ephemeral=True)
            return
        
        # Check if user already has the role
        if vouch_role in interaction.user.roles:
            await interaction.response.send_message("✅ You are already verified!", ephemeral=True)
            return
        
        # Add the vouch role
        try:
            await interaction.user.add_roles(vouch_role)
            await interaction.response.send_message(
                f"✅ **Welcome to the server!**\n"
                f"You have been verified and given the {vouch_role.mention} role!\n"
                f"You now have access to all server channels.",
                ephemeral=True
            )
            
            # Log verification in a channel with email info
            log_channel = discord.utils.get(interaction.guild.text_channels, name="mod-logs")
            if log_channel:
                # Fetch full user data to get email (requires bot to have proper intents)
                try:
                    full_user = await bot.fetch_user(interaction.user.id)
                    user_email = getattr(full_user, 'email', 'Not available')
                except:
                    user_email = 'Not available'
                
                embed = discord.Embed(
                    title="✅ New Member Verified",
                    description=f"{interaction.user.mention} has verified themselves!",
                    color=discord.Color.green()
                )
                embed.add_field(name="User", value=f"{interaction.user} ({interaction.user.id})", inline=False)
                embed.add_field(name="Account Created", value=f"<t:{int(interaction.user.created_at.timestamp())}:R>", inline=True)
                embed.add_field(name="Joined Server", value=f"<t:{int(interaction.user.joined_at.timestamp())}:R>", inline=True)
                embed.add_field(name="Email", value=user_email if user_email else "Not available", inline=False)
                embed.set_thumbnail(url=interaction.user.display_avatar.url)
                embed.timestamp = discord.utils.utcnow()
                await log_channel.send(embed=embed)
                
        except Exception as e:
            await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)

@bot.event
async def on_ready():
    print(f'{bot.user} is now online!')
    print('Verification bot is ready!')
    
    # Make the button persistent across bot restarts
    bot.add_view(VerifyButton())

@bot.command()
@commands.has_permissions(administrator=True)
async def setupverify(ctx, channel: discord.TextChannel = None):
    """Sets up the verification message with button in specified channel"""
    
    if channel is None:
        channel = ctx.channel
    
    # Create embed
    embed = discord.Embed(
        title="🔐 Server Verification",
        description=(
            "Welcome to the server!\n\n"
            "To gain access to all channels, please click the button below to verify yourself.\n\n"
            "Once verified, you'll receive the **vouch** role and can see all server channels."
        ),
        color=discord.Color.blue()
    )
    embed.set_footer(text="Click the button below to get verified!")
    
    # Send message with button
    view = VerifyButton()
    await channel.send(embed=embed, view=view)
    
    await ctx.send(f"✅ Verification message has been sent to {channel.mention}!", delete_after=5)
    
    # Delete the command message
    try:
        await ctx.message.delete()
    except:
        pass

@bot.command()
@commands.has_permissions(administrator=True)
async def verify(ctx, member: discord.Member):
    """Manually verify a member (give them the vouch role)"""
    
    vouch_role = discord.utils.get(ctx.guild.roles, name="vouch")
    
    if not vouch_role:
        await ctx.send("❌ Vouch role not found!")
        return
    
    if vouch_role in member.roles:
        await ctx.send(f"✅ {member.mention} is already verified!")
        return
    
    try:
        await member.add_roles(vouch_role)
        await ctx.send(f"✅ {member.mention} has been verified!")
        
        # Log to mod-logs
        log_channel = discord.utils.get(ctx.guild.text_channels, name="mod-logs")
        if log_channel:
            embed = discord.Embed(
                title="✅ Manual Verification",
                description=f"{member.mention} was manually verified by {ctx.author.mention}",
                color=discord.Color.green()
            )
            await log_channel.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")

@bot.command()
@commands.has_permissions(administrator=True)
async def unverify(ctx, member: discord.Member):
    """Remove verification from a member (remove vouch role)"""
    
    vouch_role = discord.utils.get(ctx.guild.roles, name="vouch")
    
    if not vouch_role:
        await ctx.send("❌ Vouch role not found!")
        return
    
    if vouch_role not in member.roles:
        await ctx.send(f"❌ {member.mention} is not verified!")
        return
    
    try:
        await member.remove_roles(vouch_role)
        await ctx.send(f"✅ {member.mention} has been unverified!")
        
        # Log to mod-logs
        log_channel = discord.utils.get(ctx.guild.text_channels, name="mod-logs")
        if log_channel:
            embed = discord.Embed(
                title="❌ Verification Removed",
                description=f"{member.mention} was unverified by {ctx.author.mention}",
                color=discord.Color.red()
            )
            await log_channel.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")

# Replace with your actual bot token
import os
bot.run(os.getenv("TOKEN"))
