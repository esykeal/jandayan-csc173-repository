"""Serve the browser game and relay WebSocket messages."""

import json
import time

import cv2
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from classifier import CATEGORIES
from hand_tracking import create_landmarker
from paths import PROJECT_ROOT

from browser_session import BrowserGame


router = APIRouter()


@router.get("/")
@router.get("/play")
def browser_game():
    return FileResponse(PROJECT_ROOT / "web" / "index.html")


def mount_website(app):
    app.mount("/web", StaticFiles(directory=PROJECT_ROOT / "web"), name="web")
    app.mount("/art", StaticFiles(directory=PROJECT_ROOT / "assets"), name="art")
    app.include_router(router)


@router.websocket("/ws/play")
async def play_socket(socket: WebSocket):
    await socket.accept()
    session = BrowserGame()
    timestamp = 0
    try:
        with create_landmarker() as landmarker:
            while True:
                event = await socket.receive()
                if event["type"] == "websocket.disconnect":
                    return

                now = time.perf_counter()
                data = event.get("bytes")
                response = {}
                if data is not None:
                    frame = None
                    if 0 < len(data) <= 300_000:
                        try:
                            frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
                        except cv2.error:
                            pass

                    cursor, point = None, None
                    if frame is not None:
                        timestamp = max(timestamp + 1, time.monotonic_ns() // 1_000_000)
                        cursor, point = session.track(frame, landmarker, timestamp, now)
                    else:
                        session.reset_pen()
                    response = {"frame": True, "cursor": cursor, "point": point}
                elif event.get("text"):
                    try:
                        message = json.loads(event["text"])
                    except json.JSONDecodeError:
                        continue
                    if isinstance(message, dict):
                        action = message.get("action")
                        if action == "preview":
                            response["preview"] = session.preview_image()
                        elif action == "undo":
                            response["strokes"] = session.undo_stroke(now)
                        elif action == "recording_options":
                            response["recording_categories"] = CATEGORIES
                        else:
                            response["clear"] = session.action(message, now)
                await socket.send_json({**session.snapshot(now), **response})
    except WebSocketDisconnect:
        pass
