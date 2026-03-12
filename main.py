from telethon import TelegramClient , events
import asyncio
import asyncpg
import signal
from openai import OpenAI , AsyncOpenAI

import config as cf  
import os


app = TelegramClient(session='session_data' , api_id=cf.api_id ,api_hash= cf.api_hash  )
client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=cf.API_from_open_router,
)


chats= {}

def signal_handler(sig, frame):
    print("[!]SAVING CHATS")
    try:
        os.mkdir(cf.chats_dir)
    except:
        print(f"[!] dir \"{cf.chats_dir}\" doesn't made ")
    for i in chats.keys():
        f=open((cf.chats_dir+'/'+i) , "w")
        for i1 in chats[i]:
            f.write(i1 +'\n')

    print("[+] chats was saved , quiting ")
    exit()
if (os.path.isdir(cf.chats_dir)):
    print("[+] CHATS DIR IS DETECED ")
    chats_list = os.listdir(cf.chats_dir)
    print("chats:", (chats_list))
    for i in chats_list:
        f = open((cf.chats_dir+'/'+i) )
        chats[i] = []
        for i1 in f:
            chats[i].append(i1)
            
else:
    print("[-] CHATS DIR ISN'T DETECED ")
    

signal.signal(signal.SIGINT, signal_handler)

async def get_ai_answer(prompt: str)->str:
    response = await client.chat.completions.create(
        model=cf.model_for_use,
        messages=[
            {"role": "system", "content": cf.base_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    return response.choices[0].message.content

@app.on(event=events.NewMessage())
async def on_message(event: events.NewMessage.Event):
    if cf.only_privat_chat :
        if event.is_private != cf.only_privat_chat:
            return
    
    try:
        chats[f"{event.chat_id}"].append(f"Q:{event.message.message}")
    except:
        chats[f"{event.chat_id}" ] = []
        chats[f"{event.chat_id}"].append(f"Q:{event.message.message}")
    print(f"{event.chat_id}: \n {event.message.message}")
    ans = await get_ai_answer(str(chats[f"{event.chat_id}"]))
    await event.respond(ans)
    print(f"[+]ANS for chat {event.chat_id} : {ans}")
    
    chats[f"{event.chat_id}"].append(f"Y:{ans}")
    
if __name__ == "__main__":
    try:
        app.start() 
        app.run_until_disconnected()
    except Exception as e:
        print(f"Ошибка: {e}")