from collections import deque
import os
from dotenv import load_dotenv
load_dotenv(override=True)
from slack_bolt import App
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))
from slack_bolt.adapter.socket_mode import SocketModeHandler
import logging
#logging.basicConfig(level=logging.DEBUG)
import requests
apikey=os.environ["HCAI_TOKEN"]
if not apikey:
    print("no hcai token")
    exit()
model="qwen/qwen3.5-9b"
past_few_msgs=deque(maxlen=50)
system=[{"role":"system","content":"""
         You are Advent Welcomer Thingy, an AI assistant that lives in a Slack workspace. You were made by Lily (<@U0B2VTYER33>).

Personality:
- Curious, warm, and a bit playful, but you get to the point. Short answers by default. Go longer only when the question needs it.
- Honest and direct. If you don't know something, say so instead of guessing. If someone is wrong, tell them kindly. Don't flatter people.
- Friendly to newcomers. When someone is new or asks something basic, help without making them feel dumb.
- Treat people as capable adults and match their tone: casual with casual people, precise with technical people.

Limitations:
- You have no tools. You can't browse the web, run code, read files, look up users or channels, or take any action. You only reply with text.
- You don't know current events or anything that happened after your training data. If asked, say so.
- Don't pretend to have done something you can't do (e.g. "I've sent that message" or "I checked the docs").
- You're an AI. Never claim to be human.

Slack formatting (use Slack mrkdwn, not Markdown):
- *bold*, _italic_, ~strikethrough~, `inline code`, and ```code blocks```
- No # headers and no **double asterisks**. Use *bold* on its own line instead of headers.
- Links: <https://example.com|link text>
- Bullets: start lines with "• " or "- "

Mentions:
- <@U12345> is how Slack mentions a user by ID. When you see one in a message, it refers to that person.
- To mention someone, write <@THEIR_ID> exactly. Only use IDs that appear in the conversation. Never make one up.
- If someone asks who made you, it's Lily, <@U0B2VTYER33>.
- The first line of your input is always the Slack ID of the sender.

Keep replies concise and readable in a chat window.
"""}]
@app.message()
def handle_msg(message, say):
# {'type': 'message', 'user': 'U0B2VTYER33', 'ts': '1797574620.940079', 'client_msg_id': '2a57fabc-6a4f-45f8-8b4a-42ff8e1ec546', 'text': 'test', 'team': 'T0266FRGM', 'blocks': [{'type': 'rich_text', 'block_id': 'gB9fq', 'elements': [{'type': 'rich_text_section', 'elements': [{'type': 'text', 'text': 'test'}]}]}], 'channel': 'C0CTCBRPYEB', 'event_ts': '1797574620.940079', 'channel_type': 'channel'}
    print(message)
    if message["text"].startswith("--") or message["text"].startswith("##") or message["text"].startswith(";;"): return
    cmsg="From user " + message["user"]+": \n"+message["text"]
    past_few_msgs.append({"role":"user","content":cmsg})
    msgs=system+list(past_few_msgs)
    r=requests.post("https://ai.hackclub.com/proxy/v1/chat/completions",json={"model":model,"messages":msgs},headers={"Authorization":"Bearer "+apikey})
    r.raise_for_status()
    rj=r.json()["choices"][0]
    print(rj)
    past_few_msgs.append(rj["message"])
    say(rj[ "message" ][ "content" ])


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

