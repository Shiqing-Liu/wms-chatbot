import os
from dotenv import load_dotenv
import anthropic

# 读取 .env 里的 API Key
load_dotenv()

# 创建客户端
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# 发送一个最简单的问题
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=256,
    messages=[
        {"role": "user", "content": "say hello in one sentence."}
    ]
)

# 打印回答
print(response.content[0].text)