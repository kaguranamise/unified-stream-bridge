from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum

class UnifiedEventType(str, Enum):
    """統一されたイベントの種別"""
    CHAT = "chat"            # 通常チャット
    SUPERCHAT = "superchat"  # スパチャ/投げ銭
    FOLLOW = "follow"        # フォロー
    SUBSCRIBE = "subscribe"  # サブスクライブ/メンバーシップ加入
    GIFT = "gift"            # ギフト送付（TikTokなど）
    UNKNOWN = "unknown"      # 未知のイベント

class AuthorInfo(BaseModel):
    """イベント送信者（ユーザー）の共通情報"""
    user_id: str = Field(..., description="プラットフォーム固有のユーザーID")
    username: str = Field(..., description="ユーザーのユニークID（@ハンドル名など）")
    display_name: str = Field(..., description="表示用ユーザー名")
    avatar_url: Optional[str] = Field(None, description="プロフィール画像のURL")
    badges: List[str] = Field(default_factory=list, description="バッジ情報（モデレーター、メンバー等）")

class UnifiedEvent(BaseModel):
    """統一されたイベントのJSONスキーマ"""
    platform: str = Field(..., description="プラットフォーム名（youtube, twitch, tiktok等）")
    event_type: UnifiedEventType = Field(..., description="統一されたイベント種別")
    timestamp: float = Field(..., description="イベント発生時のエポック秒タイムスタンプ")
    event_id: str = Field(..., description="プラットフォーム固有または生成された一意のイベントID")
    author: AuthorInfo = Field(..., description="送信者情報")
    content: Optional[str] = Field(None, description="メッセージ内容")
    payload: Dict[str, Any] = Field(default_factory=dict, description="プラットフォーム固有の生データ、または追加データ")
