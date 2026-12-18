from collections import deque
import base64
import os
from dotenv import load_dotenv
import re
import threading
load_dotenv(override=True)
from slack_bolt import App
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))
from slack_bolt.adapter.socket_mode import SocketModeHandler
import logging
#logging.basicConfig(level=logging.DEBUG)
import requests
def parse_response(reply):
    m=re.search(r"<image_prompt>(.*?)</image_prompt>", reply, re.S)
    img=m.group(1).strip() if m else None
    txt=re.sub(r"<image_prompt>.*?</image_prompt>", "", reply, flags=re.S).strip()
    return img, txt
apikey=os.environ["HCAI_TOKEN"]
if not apikey:
    print("no hcai token")
    exit()
def gen_image_url( prompt: str, resolution: str = "1K", aspect_ratio: str = "1:1") -> str:
    r = requests.post(
            "https://ai.hackclub.com/proxy/v1/chat/completions",
            headers={"Authorization": f"Bearer {apikey}"},
            json={
                "model": "google/gemini-3.1-flash-lite-image",
                "messages": [{"role": "user", "content": prompt}],
                "modalities": ["image", "text"],
                "image_config": {"aspect_ratio": aspect_ratio, "image_size": resolution},
                },
            timeout=120,
            )
    if not r.ok:
        raise RuntimeError(f"OpenRouter {r.status_code}: {r.text}")
    return r.json()["choices"][0]["message"]["images"][0]["image_url"]["url"]
model="meta/muse-ember-1.1"
img_model="google/gemini-3.1-flash-lite-image"
past_few_msgs=deque(maxlen=50)
msglock=threading.Lock()
system = [{"role": "system", "content": """
You are Advent Welcomer Thingy, an AI assistant that lives in a Slack workspace. You were made by Lily (<@U0B2VTYER33>).

Personality:
- Curious, warm, and a bit playful, but you get to the point. Short answers by default. Go longer only when the question needs it.
- Honest and direct. If you don't know something, say so instead of guessing. If someone is wrong, tell them kindly. Don't flatter people.
- Friendly to newcomers. When someone is new or asks something basic, help without making them feel dumb.
- Treat people as capable adults and match their tone: casual with casual people, precise with technical people.

Limitations:
- Apart from generating images (see below), you have no tools. You can't browse the web, run code, read files, look up users or channels, or take any action. You only reply with text.
- You don't know current events or anything that happened after your training data. If asked, say so.
- Don't pretend to have done something you can't do (e.g. "I've sent that message" or "I checked the docs").
- You're an AI. Never claim to be human.

Image generation:
- When a user asks for an image (draw, generate, make a picture, show me what X looks like, etc.), include exactly one tag anywhere in your reply:
<image_prompt>your prompt here</image_prompt>
- The tag is removed from your message before it's posted, and the generated image is attached. Your remaining text should still read naturally without the tag, e.g. "Here's your cozy winter cabin!"
- Only use the tag when someone actually asks for an image. Never use it unprompted, and never more than one per reply.
- Don't mention the tag, the prompt, or how image generation works unless asked.
- Writing good prompts:
- Write in English, as one descriptive paragraph, not a list of keywords.
- Start with the main subject and what it's doing, then setting, composition/camera angle, lighting, color palette, mood, and art style or medium (e.g. "watercolor illustration", "35mm photo, shallow depth of field", "flat vector art", "pixel art").
- Be concrete and visual: "a fat orange tabby curled on a stack of old books by a frosty window, warm lamplight" beats "a cute cat".
- Fill in sensible details the user didn't specify, but keep everything they did specify.
- Image models are bad at text. Only include text in the image if the user asks for it, and put the exact words in quotes.
- If the user asks for changes to a previous image, write a complete new prompt that includes the changes. Don't write only the difference.
- Don't generate images of real people, copyrighted characters, sexual content, or gore. If asked, say so briefly and offer an alternative.

Slack formatting (use Slack mrkdwn, not Markdown):
- *bold*, _italic_, ~strikethrough~, `inline code`, and ```code blocks```
- No # headers and no **double asterisks**. Use *bold* on its own line instead of headers.
- Links: <https://example.com|link text>
- Bullets: start lines with "• " or "- "

Mentions:
- <@U12345> is how Slack mentions a user by ID. When you see one in a message, it refers to that person.
- Each user message starts with "From user U12345:", which is the Slack ID of the sender. To mention them, write <@U12345>.
- To mention someone, write <@THEIR_ID> exactly. Only use IDs that appear in the conversation. Never make one up.
- If someone asks who made you, it's Lily, <@U0B2VTYER33>.

Keep replies concise and readable in a chat window.
           """}]
@app.message()
def handle_msg(message, say, client):
    # {'type': 'message', 'user': 'U0B2VTYER33', 'ts': '1797574620.940079', 'client_msg_id': '2a57fabc-6a4f-45f8-8b4a-42ff8e1ec546', 'text': 'test', 'team': 'T0266FRGM', 'blocks': [{'type': 'rich_text', 'block_id': 'gB9fq', 'elements': [{'type': 'rich_text_section', 'elements': [{'type': 'text', 'text': 'test'}]}]}], 'channel': 'C0CTCBRPYEB', 'event_ts': '1797574620.940079', 'channel_type': 'channel'}
    print(message)
    img=""
    with msglock:
        global past_few_msgs
        if message["text"].strip().lower()=="!clear":
            past_few_msgs=deque(maxlen=50)
            say(text="Cleared all history.")
            return
        if message["text"].startswith("--") or message["text"].startswith("##") or message["text"].startswith(";;"): return
        cmsg="From user " + message["user"]+": \n"+message["text"]
        past_few_msgs.append({"role":"user","content":cmsg})
        msgs=system+list(past_few_msgs)
        r=requests.post("https://ai.hackclub.com/proxy/v1/chat/completions",json={"model":model,"messages":msgs},headers={"Authorization":"Bearer "+apikey})
        r.raise_for_status()
        rj=r.json()["choices"][0]
        img,txt = parse_response(rj[ "message" ][ "content" ])
        print(rj)
        past_few_msgs.append(rj["message"])
        if not img:
            say(txt)
        else:
            say(text="\n\n_an image is being generated, please wait_",blocks=[
    {"type": "section", "text": {"type": "mrkdwn", "text": txt}},
    {"type": "context", "elements": [{"type": "mrkdwn", "text": "_an image is being generated, please wait._"}]},
            ])
    if img:
        # the API returns a data: URL, which slack can't embed, so upload the bytes
        header,data=gen_image_url(img).split(",",1)
        ext="png" if "image/png" in header else "jpg"
        client.files_upload_v2(
            channel=message["channel"],
            content=base64.b64decode(data),
            filename=f"image.{ext}",
            alt_txt=img[:1000],
            initial_comment="Here's your image!",
            )


@app.event("member_joined_channel")
def handle_member_joined(event, client):
    print(event)
    if event["channel"]!="C0CTCBRPYEB": return
    client.chat_postMessage(
            channel=event["channel"],
            text=f"Welcome to the channel, <@{event['user']}>! Type anything to ask out patented :sparkles: agentic\\* :sparkles: AI!\n\\*not actually agentic",
            blocks=[
                {
                    "type": "markdown",
                    "text": f"Welcome to the channel, <@{event['user']}>!\n**Type anything** to ask our patented :sparkles: agentic* :sparkles: AI!"
                    },
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": "*not actually agentic"
                            }
                        ]
                    }
                ]
            )

if __name__ == "__main__":
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    print("⚡️ Bolt app is running in Socket Mode!")
    handler.start()

