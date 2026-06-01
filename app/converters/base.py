from abc import ABC, abstractmethod
from typing import List
from app.models import UnifiedEvent

class BaseConverter(ABC):
    """
    各プラットフォームのイベントデータを統一されたスキーマに変換する抽象ベースクラス。
    新しいプラットフォームを追加する際は、このクラスを継承して実装します。
    """

    @property
    @abstractmethod
    def platform(self) -> str:
        """このコンバーターが担当するプラットフォーム識別子（例: 'youtube'）"""
        pass

    @property
    @abstractmethod
    def supported_event_types(self) -> List[str]:
        """このコンバーターがサポートする生イベント種別のリスト"""
        pass

    @abstractmethod
    def convert(self, raw_data: dict) -> UnifiedEvent:
        """
        プラットフォームの生データをUnifiedEventモデルに変換します。

        Args:
            raw_data (dict): プラットフォームから受信した生のJSONデータ

        Returns:
            UnifiedEvent: 統一されたイベントデータ
        """
        pass
