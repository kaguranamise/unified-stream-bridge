import time
from typing import List
from app.models import UnifiedEvent, AuthorInfo, UnifiedEventType
from app.converters.base import BaseConverter

class TikTokConverter(BaseConverter):
    """TikTok Liveの生データを統一イベントに変換するコンバーター"""

    @property
    def platform(self) -> str:
        return "tiktok"

    @property
    def supported_event_types(self) -> List[str]:
        # TikTok Live Webcastデータ型（ダミー定義）
        return ["comment", "gift"]

    def convert(self, raw_data: dict) -> UnifiedEvent:
        event_type_raw = raw_data.get("event_type", "comment")
        user = raw_data.get("user", {})
        
        # イベントタイプの決定
        event_type = UnifiedEventType.CHAT
        content = raw_data.get("comment", "")
        
        if event_type_raw == "gift":
            event_type = UnifiedEventType.GIFT
            gift = raw_data.get("gift", {})
            gift_name = gift.get("name", "Unknown Gift")
            repeat_count = gift.get("repeat_count", 1)
            diamond_count = gift.get("diamond_count", 0)
            content = f"Sent gift: {gift_name} x{repeat_count} ({diamond_count} diamonds)"

        # バッジ情報の収集（TikTok固有のバッジなどのダミー設定）
        badges = []
        if raw_data.get("is_moderator"):
            badges.append("moderator")
        if raw_data.get("is_subscriber"):
            badges.append("subscriber")

        author = AuthorInfo(
            user_id=user.get("id", "unknown_user"),
            username=user.get("display_id", "unknown_login"),
            display_name=user.get("nickname", "TikTok User"),
            avatar_url=user.get("avatar"),
            badges=badges
        )

        # タイムスタンプの設定（エポック秒）
        timestamp = raw_data.get("timestamp", time.time())

        return UnifiedEvent(
            platform=self.platform,
            event_type=event_type,
            timestamp=float(timestamp),
            event_id=raw_data.get("msg_id", f"tt_{int(time.time() * 1000)}"),
            author=author,
            content=content,
            payload=raw_data
        )
