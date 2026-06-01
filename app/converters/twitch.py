import time
from datetime import datetime
from typing import List
from app.models import UnifiedEvent, AuthorInfo, UnifiedEventType
from app.converters.base import BaseConverter

class TwitchConverter(BaseConverter):
    """Twitchの生データを統一イベントに変換するコンバーター"""

    @property
    def platform(self) -> str:
        return "twitch"

    @property
    def supported_event_types(self) -> List[str]:
        # Twitch EventSubイベントやIRCメッセージの種別（仮想定義）
        return ["channel.channel_points_custom_reward_redemption.add", "channel.subscribe", "twitch#chat_message"]

    def convert(self, raw_data: dict) -> UnifiedEvent:
        event_type_raw = raw_data.get("type", "twitch#chat_message")
        
        # イベントタイプの決定
        event_type = UnifiedEventType.CHAT
        content = raw_data.get("message", "")
        
        if event_type_raw == "channel.subscribe":
            event_type = UnifiedEventType.SUBSCRIBE
            content = f"Subscribed: {raw_data.get('tier', 'Tier 1')}"
        elif event_type_raw == "channel.channel_points_custom_reward_redemption.add":
            event_type = UnifiedEventType.GIFT
            content = f"Redeemed: {raw_data.get('reward_title', '')}"

        # バッジ情報の収集
        badges = raw_data.get("badges", [])

        author = AuthorInfo(
            user_id=raw_data.get("user_id", "unknown_user"),
            username=raw_data.get("user_login", "unknown_login"),
            display_name=raw_data.get("user_name", "Twitch User"),
            avatar_url=raw_data.get("avatar_url"),
            badges=badges
        )

        # タイムスタンプの設定（Twitchから送られたエポックミリ秒またはISOを変換、デフォルトは現在時刻）
        timestamp = raw_data.get("timestamp", time.time())
        if isinstance(timestamp, str):
            try:
                cleaned_dt = timestamp.replace("Z", "+00:00")
                timestamp = datetime.fromisoformat(cleaned_dt).timestamp()
            except Exception:
                timestamp = time.time()
        elif isinstance(timestamp, (int, float)):
            if timestamp > 1e11:  # ミリ秒の場合
                timestamp = timestamp / 1000.0

        return UnifiedEvent(
            platform=self.platform,
            event_type=event_type,
            timestamp=float(timestamp),
            event_id=raw_data.get("event_id", f"tw_{int(time.time() * 1000)}"),
            author=author,
            content=content,
            payload=raw_data
        )
