import os
import re
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from openai import OpenAI
from convex import ConvexClient
from datetime import timedelta
import datetime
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

@app.message("digest")
def respond_with_channel_id(message, say):
    text = message.get("text", "")
    found_ids = re.findall(CHANNEL_REGEX, text)
    chid=found_ids[0]

    blacklisted_channels = convexclient.query("channel:isBlacklisted", {})
    for x in blacklisted_channels:
        if x["chid"]==chid:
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
            sent=convexclient.mutation("channel:sentInvite",{"chId":f"{found_ids[0]}"})
            say(response.choices[0].message.content)


# Start your app
if __name__ == "__main__":
    SocketModeHandler(app, os.environ["XAPP"]).start()
