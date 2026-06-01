# Unified Stream Bridge

複数のライブ配信プラットフォーム（YouTube, Twitch等）のイベントを統一JSONスキーマに変換し、WebSocketでブロードキャストするAPIラッパーサーバーです。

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
ブラウザの開発者ツール（F12）のコンソールなどで以下のJavaScriptを実行し、WebSocket接続を確立します。
```javascript
const ws = new WebSocket("ws://localhost:8000/ws");
ws.onmessage = (event) => {
  console.log("受信イベント (Unified):", JSON.parse(event.data));
};
ws.onopen = () => console.log("WebSocket接続成功！");
```

### 2. テスト用生イベントの送信（ブロードキャスト）
別のターミナルやPostman、cURLなどから `POST http://localhost:8000/test-event` に対し生データをPOSTします。

#### YouTube風イベントの送信例:
```bash
curl -X POST "http://localhost:8000/test-event" \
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
curl -X POST "http://localhost:8000/test-event" \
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
