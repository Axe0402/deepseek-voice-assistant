import logging
import os

import gradio as gr
from openai import APIConnectionError, APIStatusError, OpenAI

logger = logging.getLogger(__name__)

STATUS_MESSAGES = {
    401: "DeepSeek rejected the API key. Check the server configuration.",
    402: "The DeepSeek account has insufficient balance.",
    429: "DeepSeek rate limit reached. Please try again shortly.",
}


def ask_deepseek(question):
    question = (question or "").strip()
    if not question:
        return "Please speak again or type a question."
    if question.startswith("Microphone error:"):
        return "Voice input is unavailable. Please try again or type a question."

    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        logger.error("DEEPSEEK_API_KEY is missing.")
        return "The server is missing its DeepSeek API key."

    try:
        with OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com",
            timeout=30.0,
            max_retries=0,
        ) as client:
            response = client.chat.completions.create(
                model=os.getenv("DEEPSEEK_MODEL", "deepseek-flash"),
                messages=[
                    {
                        "role": "system",
                        "content": "Reply in one or two short English sentences "
                                   "in plain text suitable for reading aloud.",
                    },
                    {"role": "user", "content": question},
                ],
                extra_body={"thinking": {"type": "disabled"}},
                max_tokens=256,
            )
    except APIStatusError as error:
        logger.error("DeepSeek returned HTTP %s.", error.status_code)
        return STATUS_MESSAGES.get(
            error.status_code, f"DeepSeek returned HTTP {error.status_code}."
        )
    except APIConnectionError as error:
        logger.error("DeepSeek connection failed: %s.", type(error).__name__)
        return "Unable to reach DeepSeek. Please try again."

    return (response.choices[0].message.content or "").strip() or "No answer received."


LISTEN_JS = """
() => new Promise((resolve) => {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
        resolve(["Microphone error: browser does not support speech recognition."]);
        return;
    }
    window.speechSynthesis?.cancel();
    try {
        const recognition = new Recognition();
        recognition.lang = "en-SG";
        recognition.onresult = (event) => resolve([event.results[0][0].transcript]);
        recognition.onerror = (event) => resolve(["Microphone error: " + event.error]);
        recognition.onend = () => resolve([""]);
        recognition.start();
    } catch (error) {
        resolve(["Microphone error: " + error.message]);
    }
})
"""

SPEAK_JS = """
(text) => {
    if (text && window.speechSynthesis) {
        window.speechSynthesis.cancel();
        const speech = new SpeechSynthesisUtterance(text);
        speech.lang = "en-SG";
        window.speechSynthesis.speak(speech);
    }
    return [];
}
"""

with gr.Blocks() as demo:
    gr.Markdown("# AI Voice Assistant with DeepSeek")
    question = gr.Textbox(label="Recognised text or typed question", lines=3)
    answer = gr.Textbox(label="DeepSeek response", lines=5, interactive=False)

    with gr.Row():
        start = gr.Button("Start Speaking", variant="primary")
        ask = gr.Button("Ask DeepSeek")
        replay = gr.Button("Replay Answer")
        clear = gr.Button("Clear Text")

    recorded = start.click(fn=None, outputs=[question], js=LISTEN_JS, queue=False)
    voice_reply = recorded.then(ask_deepseek, inputs=question, outputs=answer)
    voice_reply.success(fn=None, inputs=answer, js=SPEAK_JS, queue=False)

    typed_reply = ask.click(ask_deepseek, inputs=question, outputs=answer)
    typed_reply.success(fn=None, inputs=answer, js=SPEAK_JS, queue=False)
    replay.click(fn=None, inputs=answer, js=SPEAK_JS, queue=False)
    clear.click(
        fn=None,
        outputs=[question, answer],
        js="() => { window.speechSynthesis?.cancel(); return ['', '']; }",
        queue=False,
    )

if __name__ == "__main__":
    password = os.getenv("APP_PASSWORD")
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "7860")),
        auth=("demo", password) if password else None,
    )
