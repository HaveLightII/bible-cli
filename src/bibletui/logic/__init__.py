"""邏輯庫查詢（選用功能，需 bibletool[logic] extra）。

本子套件相依 packaging（由 logic extra 帶入），預設安裝不含此相依，
cli 以匯入失敗判斷 extra 是否已安裝。
"""

from packaging.version import Version

__all__ = ["Version"]
