# Unified Stream Bridge

複数のライブ配信プラットフォーム（YouTube, Twitch, TikTok, Kick等）のイベントを統一JSONスキーマに変換し、WebSocketでブロードキャストするAPIラッパーサーバーです。

## 特徴
1. **統一スキーマ定義**: Pydanticを用いた堅牢なスキーマ定義。
2. **動的プラグインシステム**: `app/converters/` 内に `BaseConverter` を継承したクラスを配置するだけで、自動でロードされます。AIがコードを自動生成して新規配置するだけで拡張可能です。
3. **リアルタイム配信**: WebSocketによる一斉ブロードキャスト。

## 動作要件
- Python 3.9以上

## セットアップと起動方法

1. **依存パッケージのインストール**:
   ```bash
   pip install -r requirements.txt
   ```

2. **サーバーの起動**:
   ```bash
   uvicorn app.main:app --reload
   ```
   起動後、 `http://127.0.0.1:8000/` にアクセスして動作確認ができます。

## 動作確認手順

### 1. WebSocketクライアントの接続
ブラウザで `http://127.0.0.1:8000/` を開いた状態で、開発者ツール（F12）のコンソールなどで以下のJavaScriptを実行し、WebSocket接続を確立します（ブラウザのセキュリティ制限を回避するため）。
```javascript
const ws = new WebSocket("ws://127.0.0.1:8000/ws");
ws.onmessage = (event) => {
  console.log("受信イベント (Unified):", JSON.parse(event.data));
};
ws.onopen = () => console.log("WebSocket接続成功！");
```

### 2. テスト用生イベントの送信（ブロードキャスト）
別のターミナル（PowerShell等）から `POST http://127.0.0.1:8000/test-event` に対し生データをPOSTします。

#### YouTube風イベントの送信例:
```bash
curl -X POST "http://127.0.0.1:8000/test-event" \
     -H "Content-Type: application/json" \
     -d "{
       \"platform\": \"youtube\",
       \"raw_data\": {
         \"kind\": \"youtube#liveChatSuperChatEvent\",
         \"id\": \"yt_sc_9999\",
         \"snippet\": {
           \"publishedAt\": \"2026-06-01T15:00:00Z\",
           \"displayMessage\": \"応援しています！\",
           \"commentText\": \"応援しています！\",
           \"superChatDetails\": {
             \"amountMicros\": 500000000,
             \"currency\": \"JPY\"
           }
         },
         \"authorDetails\": {
           \"channelId\": \"UC_youtube_channel_id\",
           \"displayName\": \"スパチャ太郎\",
           \"profileImageUrl\": \"https://example.com/yt_avatar.png\",
           \"isChatOwner\": false,
           \"isChatModerator\": false,
           \"isChatSponsor\": true
         }
       }
     }"
```

#### Twitch風イベントの送信例:
```bash
curl -X POST "http://127.0.0.1:8000/test-event" \
     -H "Content-Type: application/json" \
     -d "{
       \"platform\": \"twitch\",
       \"raw_data\": {
         \"type\": \"channel.subscribe\",
         \"event_id\": \"tw_sub_8888\",
         \"user_id\": \"twitch_user_123\",
         \"user_login\": \"sub_user\",
         \"user_name\": \"サブスク次郎\",
         \"tier\": \"Tier 2\",
         \"badges\": [\"subscriber\", \"moderator\"],
         \"timestamp\": \"2026-06-01T15:05:00Z\"
       }
     }"
```

送信後、WebSocket接続側のコンソールに、統一スキーマ `UnifiedEvent` にパースされたデータが表示されればテスト成功です。

---

# Unified Stream Bridge (English Version)

An extensible API wrapper server that consolidates events from multiple live streaming platforms (YouTube, Twitch, TikTok, Kick) into a single, unified JSON schema and broadcasts them to clients via WebSockets.

## Features
1. **Unified Schema**: Robust data validation and parsing using Pydantic.
2. **Dynamic Plugin System**: Automatically detects and loads any class inheriting from `BaseConverter` within the `app/converters/` directory. Easy to extend without modifying the core server code.
3. **Real-time Broadcast**: Instant event broadcasting using WebSockets.

## Requirements
- Python 3.9+

## Setup & Run

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Server**:
   ```bash
   uvicorn app.main:app --reload
   ```
   Once started, you can access the server status at `http://127.0.0.1:8000/`.

## Verification Steps

### 1. Connect WebSocket Client
Open your browser's developer console (F12) on `http://127.0.0.1:8000/` and run the following (to bypass security policies):
```javascript
const ws = new WebSocket("ws://127.0.0.1:8000/ws");
ws.onmessage = (event) => {
  console.log("Unified Event Received:", JSON.parse(event.data));
};
ws.onopen = () => console.log("WebSocket Connected!");
```

### 2. Send Test Event (Broadcast)
Open another terminal (e.g. PowerShell) and execute a command to send mock raw payload data.

#### YouTube SuperChat Example:
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/test-event" -Method Post -ContentType "application/json; charset=utf-8" -Body '{"platform": "youtube", "raw_data": {"kind": "youtube#liveChatSuperChatEvent", "id": "yt_sc_9999", "snippet": {"publishedAt": "2026-06-01T15:00:00Z", "displayMessage": "応援しています！", "commentText": "応援しています！", "superChatDetails": {"amountMicros": 500000000, "currency": "JPY"}}, "authorDetails": {"channelId": "UC_youtube_channel_id", "displayName": "スパチャ太郎", "profileImageUrl": "https://example.com/yt_avatar.png", "isChatOwner": false, "isChatModerator": false, "isChatSponsor": true}}}'
```

#### Twitch Subscription Example:
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/test-event" -Method Post -ContentType "application/json; charset=utf-8" -Body '{"platform": "twitch", "raw_data": {"type": "channel.subscribe", "event_id": "tw_sub_8888", "user_id": "twitch_user_123", "user_login": "sub_user", "user_name": "サブスク次郎", "tier": "Tier 2", "badges": ["subscriber", "moderator"], "timestamp": "2026-06-01T15:05:00Z"}}'
```
