import json
from typing import Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel, Field

from app.models import UnifiedEvent
from app.converter_registry import registry

app = FastAPI(
    title="Unified Stream Bridge API",
    description="複数配信プラットフォームのイベントを統一し、WebSocketでブロードキャストするAPIサーバー",
    version="1.0.0"
)

# 接続中の WebSocket クライアントを管理するセット
active_connections: Set[WebSocket] = set()

# テスト用イベント受信用のPydanticモデル
class TestEventPayload(BaseModel):
    platform: str = Field(..., description="プラットフォーム名（youtube, twitchなど）")
    raw_data: dict = Field(..., description="プラットフォームから受信した想定の生のイベントJSON")

async def broadcast_event(event: UnifiedEvent):
    """接続されているすべてのWebSocketクライアントにイベントを配信します"""
    if not active_connections:
        return
        
    event_json = event.model_dump_json()
    
    # 接続切れのクライアントを安全に除外しながらブロードキャスト
    disconnected_clients = set()
    for connection in active_connections:
        try:
            await connection.send_text(event_json)
        except Exception:
            disconnected_clients.add(connection)
            
    for client in disconnected_clients:
        active_connections.remove(client)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "supported_platforms": registry.get_supported_platforms()
    }

@app.post("/test-event")
async def receive_test_event(payload: TestEventPayload):
    """
    テスト用の生イベントを受け取り、対応するコンバーターで
    UnifiedEvent に変換した上で WebSocket クライアントへブロードキャストします。
    """
    try:
        # レジストリからコンバーターを取得
        converter = registry.get_converter(payload.platform)
        # 生データを統一スキーマに変換
        unified_event = converter.convert(payload.raw_data)
        # ブロードキャスト
        await broadcast_event(unified_event)
        return {
            "status": "success",
            "message": "Event converted and broadcasted",
            "data": unified_event
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"変換中にエラーが発生しました: {str(e)}")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """クライアントが配信イベントをリアルタイムに受信するためのWebSocketエンドポイント"""
    await websocket.accept()
    active_connections.add(websocket)
    print(f"[WebSocket] クライアントが接続しました。現在の接続数: {len(active_connections)}")
    
    try:
        while True:
            # クライアントからのメッセージ待ち（今回は基本受信のみでブロードキャスト主体）
            data = await websocket.receive_text()
            # 必要に応じてクライアントからのリクエスト処理などをここに記述
            await websocket.send_text(json.dumps({"info": "Message received", "echo": data}))
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        print(f"[WebSocket] クライアントが切断しました。現在の接続数: {len(active_connections)}")
    except Exception as e:
        if websocket in active_connections:
            active_connections.remove(websocket)
        print(f"[WebSocket] エラーによる切断: {e}")
