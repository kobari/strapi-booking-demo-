from datetime import date, time
from typing import Dict, List, Any, Optional
import httpx
from app.config import settings


class StrapiClient:
    """Strapi API クライアント"""
    
    def __init__(self):
        self.base_url = f"{settings.strapi_url}/api"
        self.headers = {
            "Authorization": f"Bearer {settings.strapi_api_token}",
            "Content-Type": "application/json"
        }
    
    async def check_existing_reservations(
        self,
        staff_id: int,
        reservation_date: date,
        start_time: time,
        end_time: time
    ) -> List[Dict[str, Any]]:
        """
        既存予約の重複チェック
        
        指定されたスタッフ・日付・時間帯に予約が存在するかチェック
        """
        params = {
            "filters[staff][id][$eq]": staff_id,
            "filters[date][$eq]": reservation_date.isoformat(),
            "filters[start_time][$lt]": end_time.strftime("%H:%M:%S"),
            "filters[end_time][$gt]": start_time.strftime("%H:%M:%S"),
            "filters[status][$ne]": "canceled",
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/reservations",
                headers=self.headers,
                params=params,
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()
            return data.get("data", [])
    
    async def find_available_time_slot(
        self,
        staff_id: int,
        reservation_date: date,
        start_time: time,
        end_time: time
    ) -> Optional[Dict[str, Any]]:
        """
        利用可能な TimeSlot を検索
        
        指定された条件に合致する利用可能な TimeSlot を取得
        """
        params = {
            "filters[staff][id][$eq]": staff_id,
            "filters[date][$eq]": reservation_date.isoformat(),
            "filters[start_time][$eq]": start_time.strftime("%H:%M:%S"),
            "filters[end_time][$eq]": end_time.strftime("%H:%M:%S"),
            "filters[is_available][$eq]": "true",
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/time-slots",
                headers=self.headers,
                params=params,
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()
            slots = data.get("data", [])
            return slots[0] if slots else None
    
    async def lock_time_slot(self, slot_id: int) -> bool:
        """
        TimeSlot をロック（is_available を false に更新）
        
        楽観的ロック方式で TimeSlot を確保
        Returns:
            bool: ロック成功時 True、失敗時 False
        """
        payload = {
            "data": {
                "is_available": False
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/time-slots/{slot_id}",
                headers=self.headers,
                json=payload,
                timeout=10.0
            )
            response.raise_for_status()
            return True
    
    async def create_reservation(self, reservation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        予約を作成
        
        Args:
            reservation_data: 予約データ
            
        Returns:
            作成された予約データ
        """
        payload = {"data": reservation_data}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/reservations",
                headers=self.headers,
                json=payload,
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
    
    async def get_reservation(self, reservation_id: int) -> Dict[str, Any]:
        """
        予約情報を取得
        
        Args:
            reservation_id: 予約ID
            
        Returns:
            予約データ
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/reservations/{reservation_id}",
                headers=self.headers,
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
    
    async def cancel_reservation(self, reservation_id: int) -> Dict[str, Any]:
        """
        予約をキャンセル
        
        Args:
            reservation_id: 予約ID
            
        Returns:
            更新された予約データ
        """
        payload = {
            "data": {
                "status": "canceled"
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/reservations/{reservation_id}",
                headers=self.headers,
                json=payload,
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()

