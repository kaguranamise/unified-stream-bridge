import os
import importlib
import inspect
import sys
from typing import Dict
from app.converters.base import BaseConverter

class ConverterRegistry:
    """
    app/converters/ ディレクトリ以下の Python ファイルを動的インポートし、
    BaseConverter の実装クラスを自動的にロード・管理するレジストリクラス。
    """
    def __init__(self):
        self._converters: Dict[str, BaseConverter] = {}
        self.load_converters()

    def load_converters(self):
        """converters ディレクトリ内のモジュールを走査してロードします"""
        # convertersディレクトリの絶対パスを取得
        converters_dir = os.path.join(os.path.dirname(__file__), "converters")
        
        # システムパスに追加してインポート可能にする
        if converters_dir not in sys.path:
            sys.path.insert(0, converters_dir)

        # converters配下のPythonファイルを走査
        if os.path.exists(converters_dir):
            for filename in os.listdir(converters_dir):
                if filename.endswith(".py") and filename != "__init__.py" and filename != "base.py":
                    module_name = filename[:-3]
                    try:
                        # 動的インポート
                        module = importlib.import_module(f"app.converters.{module_name}")
                        # モジュール内のクラスを走査
                        for name, obj in inspect.getmembers(module, inspect.isclass):
                            # BaseConverter を継承しており、かつ抽象クラス自身ではないクラスを探す
                            if issubclass(obj, BaseConverter) and obj is not BaseConverter:
                                converter_instance = obj()
                                platform = converter_instance.platform.lower()
                                self._converters[platform] = converter_instance
                                print(f"[Registry] ロード成功: プラットフォーム '{platform}' -> クラス '{name}'")
                    except Exception as e:
                        print(f"[Registry] モジュール '{module_name}' のロード中にエラーが発生しました: {e}", file=sys.stderr)
        else:
            print(f"[Registry] エラー: converters ディレクトリが見つかりません: {converters_dir}", file=sys.stderr)

    def get_converter(self, platform: str) -> BaseConverter:
        """指定されたプラットフォームのコンバーターを取得します"""
        converter = self._converters.get(platform.lower())
        if not converter:
            raise ValueError(f"サポートされていないプラットフォームです: {platform}")
        return converter

    def get_supported_platforms(self) -> list:
        """ロードされたプラットフォームのリストを取得します"""
        return list(self._converters.keys())

# グローバルなシングルトンインスタンスとして公開
registry = ConverterRegistry()
