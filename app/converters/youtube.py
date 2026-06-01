import time
from datetime import datetime
from typing import List
from app.models import UnifiedEvent, AuthorInfo, UnifiedEventType
from app.converters.base import BaseConverter

class YouTubeConverter(BaseConverter):
    """YouTubeの生データを統一イベントに変換するコンバーター"""

    @property
    def platform(self) -> str:
        return "youtube"

    @property
    def supported_event_types(self) -> List[str]:
        # YouTubeライブチャットイベントの種別（仮想定義）
        return ["youtube#liveChatMessage", "youtube#liveChatSuperChatEvent"]

    def convert(self, raw_data: dict) -> UnifiedEvent:
        snippet = raw_data.get("snippet", {})
        author_details = raw_data.get("authorDetails", {})
        
        # イベント種別の判定
        raw_type = raw_data.get("kind", "")
        event_type = UnifiedEventType.CHAT
        content = snippet.get("displayMessage")
        
        if raw_type == "youtube#liveChatSuperChatEvent":
            event_type = UnifiedEventType.SUPERCHAT
            superchat_details = snippet.get("superChatDetails", {})
            amount = superchat_details.get("amountMicros", 0) / 1000000
            currency = superchat_details.get("currency", "USD")
            content = f"[{currency} {amount}] {snippet.get('commentText', '')}"
            
        # バッジ（モデレーター、メンバーなど）のパース
        badges = []
        if author_details.get("isChatOwner"):
            badges.append("owner")
        if author_details.get("isChatModerator"):
            badges.append("moderator")
        if author_details.get("isChatSponsor"):
            badges.append("member")

        author = AuthorInfo(
            user_id=author_details.get("channelId", "unknown_channel"),
            username=author_details.get("channelId", "unknown_channel"),  # YouTubeはIDをハンドルとして使用する想定
            display_name=author_details.get("displayName", "YouTube User"),
            avatar_url=author_details.get("profileImageUrl"),
            badges=badges
        )

        # タイムスタンプのパース（ISO 8601からエポック秒へ。取得できない場合は現在時刻）
        published_at = snippet.get("publishedAt")
        timestamp = time.time()
        if published_at:
            try:
                # ISO 8601形式の文字列パース（Zや+00:00を考慮）
                cleaned_dt = published_at.replace("Z", "+00:00")
                timestamp = datetime.fromisoformat(cleaned_dt).timestamp()
            except Exception:
                pass

        return UnifiedEvent(
            platform=self.platform,
            event_type=event_type,
            timestamp=timestamp,
            event_id=raw_data.get("id", f"yt_{int(time.time() * 1000)}"),
            author=author,
            content=content,
            payload=raw_data
        )
