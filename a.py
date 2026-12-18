import os
from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
import logging
load_dotenv()

app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

# Listen for messages containing "hello"
@app.message("hello")
def handle_hello(message, say):
    say(f"hi user!")


@app.event("member_joined_channel")
def handle_member_joined(event, client):
    print(event)
    if event["channel"]!="C0CTCBRPYEB": return
    client.chat_postMessage(
        channel=event["channel"],
        text=f"Welcome to the channel, <@{event['user']}>!"
    )

if __name__ == "__main__":
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    print("⚡️ Bolt app is running in Socket Mode!")
    handler.start()

