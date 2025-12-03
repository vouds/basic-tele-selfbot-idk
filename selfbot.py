from telethon import TelegramClient, events
from telethon.tl import functions
from telethon.tl.functions.channels import CreateChannelRequest
from telethon.tl.functions.messages import ExportChatInviteRequest

api_id = 1234567
api_hash = "1a2b3c4d"
client = TelegramClient("userbot", api_id, api_hash)

ADDRESSES = {
    "btc": "btc addy here",
    "eth": "eth addy here",
    "sol": "sol addy here",
    "ltc": "ltc addy here"
}

async def ensure_dm(event):
    if not event.is_private:
        await event.reply("❌ This command only works in DMs.")
        return False
    return True

@client.on(events.NewMessage(pattern=r"#(btc|eth|sol|ltc)"))
async def send_address(event):
    coin = event.pattern_match.group(1)
    await event.edit(f"**{coin.upper()} Address:**\n`{ADDRESSES[coin]}`")

@client.on(events.NewMessage(pattern="#bc"))
async def block_and_clear(event):
    if not await ensure_dm(event):
        return
    await event.edit("Clearing entire chat & blocking user...")
    user = await event.get_chat()
    await client(functions.messages.DeleteHistoryRequest(peer=user.id, max_id=0, revoke=True))
    await client(functions.contacts.BlockRequest(user.id))
    await event.edit("✅ Chat cleared & user blocked.")

fed_active = False
fed_target = None

@client.on(events.NewMessage(pattern=r"#purge(?:\s+(\d+))?"))
async def purge_cmd(event):
    
    amount = event.pattern_match.group(1)
    if not amount:
        return await event.reply("Usage: `#purge <amount>`")

    try:
        amount = int(amount)
        if amount < 1:
            return await event.reply("⚠️ Amount must be at least 1.")
    except:
        return await event.reply("Usage: `#purge <amount>`")

    me = await client.get_me()
    message_ids = []

    async for msg in client.iter_messages(event.chat_id, limit=5000):
        if msg.sender_id == me.id:
            message_ids.append(msg.id)

        if len(message_ids) >= amount:
            break

    if not message_ids:
        return await event.reply("No messages found to delete.")

    try:
        await client.delete_messages(event.chat_id, message_ids)
        await event.reply(f"✅ Deleted {len(message_ids)} messages.")
    except Exception as e:
        await event.reply(f"⚠️ Error deleting messages: `{e}`")

@client.on(events.NewMessage(pattern="#fed"))
async def fed_enable(event):
    global fed_active, fed_target
    if not await ensure_dm(event):
        return
    user = await event.get_chat()
    fed_target = event.chat_id
    fed_active = True
    await event.edit("fed mode on")
    await client.send_message("me", f" **FED MODE ENABLED**\n\n **Username:** @{user.username}\n **User ID:** `{user.id}`")

@client.on(events.NewMessage(pattern="#unfed"))
async def fed_disable(event):
    global fed_active, fed_target
    if not await ensure_dm(event):
        return
    fed_active = False
    fed_target = None
    await event.edit("fed mode off")

@client.on(events.NewMessage)
async def fed_forward(event):
    global fed_active, fed_target
    if fed_active and event.chat_id == fed_target:
        try:
            await event.forward_to("me")
        except:
            pass


@client.on(events.NewMessage(pattern="#mm"))
async def mm(event):
    if not await ensure_dm(event):
        return
    result = await client(CreateChannelRequest(
        title="REPLACE WITH YOUR NAME MM",
        about="t.me/VOUCHES CHANNEL",
        megagroup=True
    ))
    chat = result.chats[0]
    chat_id = chat.id
    invite = await client(ExportChatInviteRequest(chat_id))
    link = invite.link
    await event.edit(f"Please join and share this link with the other user(s) involved in the deal:\n\n{link}")
    await client.send_message(
        chat_id,
        "__Thank you for using my Middleman service.__\n\n"
        "**Vouches:** t.me/UR VOUCH CHANNEL\n\n"
        "> Please state your deal:\n"
        "> Who is the buyer, who is the seller\n"
        "> What crypto and how much"
    )

@client.on(events.NewMessage(pattern="#cmds"))
async def cmds(event):
    text = (
        "**COMMAND LIST**\n\n"
        "`#btc` – BTC address\n"
        "`#eth` – ETH address\n"
        "`#sol` – SOL address\n"
        "`#ltc` – LTC address\n"
        "`#bc` – block + clear\n"
        "`#fed` – fed saves all dms\n"
        "`#unfed` – disable fed\n"
        "`#mm` – create MM group\n"
        "`#purge` – delete messages\n"
    )
    await event.edit(text)

print("Userbot running...")
client.start()
client.run_until_disconnected()
