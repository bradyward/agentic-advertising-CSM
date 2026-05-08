from dotenv import load_dotenv
import os
import anthropic

load_dotenv()

class AnthropicAgentModel:
    def __init__(self, model_id, api_key):
        self.model_id = model_id
        self.client   = anthropic.Anthropic(api_key=api_key)

    def call(self, system_prompt, messages, tools=None):
        kwargs = {
            "model":      self.model_id,
            "max_tokens": 4096,
            "system":     system_prompt,
            "messages":   messages,
        }

        if tools:
            kwargs["tools"] = tools

        response = self.client.messages.create(**kwargs)

        content = []
        for block in response.content:
            if block.type == "text":
                content.append({"type": "text", "text": block.text})
            elif block.type == "tool_use":
                content.append({
                    "type":  "tool_use",
                    "id":    block.id,
                    "name":  block.name,
                    "input": block.input,
                })

        return {"stop_reason": response.stop_reason, "content": content}


class AgentModel:
    def __init__(self, llm):
        self.llm = llm

    def run(self, system_prompt, user_message, tools, execute_tool):
        messages = [{"role": "user", "content": user_message}]

        while True:
            response = self.llm.call(system_prompt, messages, tools)

            if response["stop_reason"] == "end_turn":
                return next(b["text"] for b in response["content"] if b["type"] == "text")

            messages.append({"role": "assistant", "content": response["content"]})

            tool_results = []
            for block in response["content"]:
                if block["type"] == "tool_use":
                    result = execute_tool(block["name"], block["input"])
                    tool_results.append({
                        "type":        "tool_result",
                        "tool_use_id": block["id"],
                        "content":     str(result),
                    })

            messages.append({"role": "user", "content": tool_results})


def get_agent_model():
    model = os.getenv("MODEL_CHAT")
    key   = os.getenv("ANTHROPIC_API_KEY")
    print(f"Using Anthropic API with model: {model}")
    return AgentModel(AnthropicAgentModel(model_id=model, api_key=key))
