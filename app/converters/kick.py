import time
from datetime import datetime
from typing import List
from app.models import UnifiedEvent, AuthorInfo, UnifiedEventType
from app.converters.base import BaseConverter

class KickConverter(BaseConverter):
    """Kickの生データを統一イベントに変換するコンバーター"""

    @property
    def platform(self) -> str:
        return "kick"

    @property
    def supported_event_types(self) -> List[str]:
        # KickのPusherイベント名など（仮想定義）
        return ["App\\Events\\ChatMessageEvent", "App\\Events\\SubscriptionEvent"]

    def convert(self, raw_data: dict) -> UnifiedEvent:
        event_name = raw_data.get("event", "App\\Events\\ChatMessageEvent")
        data = raw_data.get("data", {})
        
        event_type = UnifiedEventType.CHAT
        content = data.get("content", "")
        
        if event_name == "App\\Events\\SubscriptionEvent":
            event_type = UnifiedEventType.SUBSCRIBE
            content = f"Subscribed: Tier {data.get('tier', 1)}"

        # ユーザー情報の取得
        sender = data.get("sender", {})
        identity = sender.get("identity", {})
        badges = identity.get("badges", [])

        author = AuthorInfo(
            user_id=str(sender.get("id", "unknown_user")),
            username=sender.get("slug", "unknown_slug"),
            display_name=sender.get("username", "Kick User"),
            avatar_url=sender.get("avatar"),
            badges=badges
        )

        # タイムスタンプの取得
        created_at = data.get("created_at")
        timestamp = time.time()
        if created_at:
            try:
                cleaned_dt = created_at.replace("Z", "+00:00")
                timestamp = datetime.fromisoformat(cleaned_dt).timestamp()
            except Exception:
                pass

        return UnifiedEvent(
            platform=self.platform,
            event_type=event_type,
            timestamp=float(timestamp),
            event_id=data.get("id", f"kk_{int(time.time() * 1000)}"),
            author=author,
            content=content,
            payload=raw_data
        )
