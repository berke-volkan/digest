import os
import re
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from openai import OpenAI
from convex import ConvexClient
from datetime import timedelta
import datetime
import random

today=datetime.datetime.now()
yesterday = today - timedelta(days=1)
ts= yesterday.timestamp()


openclient = OpenAI(
    api_key=os.environ.get("AI"),
    base_url="https://ai.hackclub.com/proxy/v1"
)

convexclient = ConvexClient("https://terrific-kiwi-864.convex.cloud")




app = App(token=os.environ.get("XOXB"))

CHANNEL_REGEX = r"<#(C[A-Z0-9]+)\|?.*?>"


msgs=["""👀 Ooh, what did I miss?

Someone asked for the highlights, so I'm currently reading through the last 24 hours of chaos in here to cook up a summary.

The Plan: I'm going to assume you love my work, so I'll keep this channel unlocked for future summaries.

If you want me to mind my own business next time, smash that Blacklist button below.""","""🤖 Beep Boop. Analyzing Human Nonsense.

I have been summoned to summarize the last 24 hours of this channel. I am processing your memes and typos as we speak.

Directive: Unless you stop me, I will assume I have clearance to return here for future summaries. (Resistance is futile, but clicking the button below actually works).

Click Blacklist to banish me from this channel in the future.""","""📚 TL;DR Mode: ACTIVATED

Let's be real, nobody is scrolling back that far. I'm generating a smart summary of the last 24 hours right now!

Future Stuff: I'll stick around for future digests because I'm helpful like that. If you ignore this, we're best friends now.

If you hate convenience (or robots), click Blacklist to block future summaries."""]

blocks=[
		{
			"type": "actions",
			"elements": [
				{
					"type": "button",
					"text": {
						"type": "plain_text",
						"text": " 🤐 No Bots Allowed (Blacklist",
						"emoji": True
					},
					"value": "black",
					"action_id": "blacklisted"
				},
				{
					"type": "button",
					"text": {
						"type": "plain_text",
						"text": " 🍿 Let Him Cook (Whitelist)",
						"emoji": True
					},
					"value": "white",
					"action_id": "whitelisted"
				}
			]
		}
	]

@app.message("digest")
def respond_with_channel_id(message, say):
    text = message.get("text", "")
    found_ids = re.findall(CHANNEL_REGEX, text)
    chid=found_ids[0]

    blacklisted_channels = convexclient.query("channel:isBlacklisted", {})
    blacklistedch=False    
    whitelisted_channels=convexclient.query("channel:isWhitelisted", {})
    whitelistedch=False
    requested_channels=convexclient.query("channel:isRequested", {})
    requestedtedch=False

    for x in blacklisted_channels:
        if x["chid"]==chid:
            blacklistedch=True

    for x in whitelisted_channels:
        if x["chid"]==chid:
            whitelistedch=True
    for x in requested_channels:
        if x["chid"]==chid:
            requestedtedch=True
    
    
    if (blacklistedch):
        say("This channel is blacklisted. Cannot provide digest.")
    else:
            join=app.client.conversations_join(channel=chid)
            result = app.client.conversations_history(channel=chid,oldest=f"{ts}")
            conversation_history = result["messages"]
            messages=[]
            for x in conversation_history:
                if x["type"]=="message":
                    messages.append(x)
            response = openclient.chat.completions.create(
                 model="qwen/qwen3-32b",
                 messages=[{"role": "user", "content": f"Create a digest of following messages.It should be short & focus on important information: {messages}"}])
            if not requestedtedch:
                sent=convexclient.mutation("channel:invite",{"chId":f"{found_ids[0]}"})
            chcreator=app.client.conversations_info(channel=chid)["channel"]["creator"]
            if not requestedtedch and not whitelistedch:
                a= app.client.chat_postMessage(channel=chcreator,text="Action required: Whitelist or Blacklist?",  blocks=[
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": random.choice(msgs)
            }
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "🤐 No Bots Allowed (Blacklist)",
                        "emoji": True
                    },
                    "value": f"{chid}",
                    "action_id": "blacklisted"
                },
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "🍿 Let Him Cook (Whitelist)",
                        "emoji": True
                    },
                    "value": f"{chid}",
                    "action_id": "whitelisted"
                }
            ]
        }])
            say(response.choices[0].message.content)


@app.action("blacklisted")
def blacklisted(ack, body, logger):
    ack()
    id=body["actions"][0]["value"]
    blacklist=convexclient.mutation("channel:blacklist",{"chId":f"{id}"})
    print(body)
    a= app.client.chat_postMessage(channel=body["user"]["id"],text="Hey! Blacklisted your channel.")
@app.action("whitelisted")
def blacklisted(ack, body, logger):
    ack()
    id=body["actions"][0]["value"]
    blacklist=convexclient.mutation("channel:whitelist",{"chId":f"{id}"})
    print(body)
    a= app.client.chat_postMessage(channel=body["user"]["id"],text="Hey! Whitelisted your channel.")
        
    


if __name__ == "__main__":
    SocketModeHandler(app, os.environ["XAPP"]).start()
