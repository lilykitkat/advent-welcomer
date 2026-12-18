# Advent Welcomer Thingy

This is a welcomer Slack bot made for day 4 of [Hack Club Advent](https://advent.hackclub.com). It also has an AI assistant and image generation tools.

## Features
- Welcomes people joining the channel.
- Says goodbye to people leaving the channel.
- An AI assistant (with finite context) answers people's messages in the channel. A lock is used to prevent the context from corrupting on simultaneous messages.
- The AI assistant can be asked to generate an image. Asking for "the tagged test image" returns a 100x100 placeholder without calling the image model. The lock is not held while generating an image.
- Sending `!clear` clears the context.

## How to run

1. Install the app as in `manifest.json` and add `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN`, and `HCAI_TOKEN` to a `.env` file. Optionally add `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` (with Workers AI permission) as a fallback for image generation.
2. (optional) Modify `a.py` with the channel ID if you want it for another channel.
3. Run `a.py`.
