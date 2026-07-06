import base64
import os
import subprocess
import tempfile

import requests
import rumps
from AppKit import (
    NSApp,
    NSApplication,
    NSApplicationActivationPolicyAccessory,
    NSApplicationActivationPolicyRegular,
)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "moondream"


def take_screenshot() -> str:
    path = os.path.join(tempfile.gettempdir(), "screen_agent_shot.png")
    subprocess.run(["screencapture", "-x", path], check=True)
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def ask_model(question: str, image_b64: str) -> str:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": question,
            "images": [image_b64],
            "stream": False,
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["response"]


class ScreenAgent(rumps.App):
    def __init__(self):
        super().__init__("🤖", quit_button="Выход")

    @rumps.clicked("Спросить про экран")
    def ask(self, _):
        NSApp.setActivationPolicy_(NSApplicationActivationPolicyRegular)
        NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
        window = rumps.Window(
            title="Что непонятно на экране?",
            message="Опиши вопрос — я сделаю скриншот и отвечу.",
            default_text="",
            ok="Спросить",
            cancel="Отмена",
            dimensions=(320, 100),
        )
        response = window.run()
        NSApp.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
        if not response.clicked or not response.text.strip():
            return

        try:
            image_b64 = take_screenshot()
            answer = ask_model(response.text.strip(), image_b64)
        except Exception as e:
            NSApp.setActivationPolicy_(NSApplicationActivationPolicyRegular)
            NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
            rumps.alert(title="Ошибка", message=str(e))
            NSApp.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
            return

        NSApp.setActivationPolicy_(NSApplicationActivationPolicyRegular)
        NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
        rumps.alert(title="Ответ", message=answer)
        NSApp.setActivationPolicy_(NSApplicationActivationPolicyAccessory)


if __name__ == "__main__":
    ScreenAgent().run()
