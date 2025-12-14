from typing import Dict, Any
from datetime import date, time
from fastapi import HTTPException
from app.strapi_client import StrapiClient
from app.models import ReservationRequest, ReservationStatus


class ReservationService:
    """予約サービス - ビジネスロジック実装"""
    
    def __init__(self):
        self.strapi_client = StrapiClient()
    
    async def create_reservation(self, request: ReservationRequest) -> Dict[str, Any]:
        """
        予約を作成する（TimeSlot ロック方式）
        
        処理フロー:
        1. TimeSlot の存在確認と取得
        2. TimeSlot のロック（is_available = false に更新）
        3. 既存予約の重複チェック
        4. 予約の作成
        
        Args:
            request: 予約リクエスト
            
        Returns:
            作成された予約データ
            
        Raises:
            HTTPException: 予約が作成できない場合
        """
        
        # ① TimeSlot の検索
        time_slot = await self.strapi_client.find_available_time_slot(
            staff_id=request.staff_id,
            reservation_date=request.date,
            start_time=request.start_time,
            end_time=request.end_time
        )
        
        if not time_slot:
            raise HTTPException(
                status_code=404,
                detail="指定された時間帯に利用可能な TimeSlot が見つかりません"
            )
        
        slot_id = time_slot["id"]
        
        # ② TimeSlot をロック
        try:
            await self.strapi_client.lock_time_slot(slot_id)
        except Exception as e:
            raise HTTPException(
                status_code=409,
                detail=f"TimeSlot のロックに失敗しました: {str(e)}"
            )
        
        # ③ 既存予約の重複チェック（二重チェック）
        existing_reservations = await self.strapi_client.check_existing_reservations(
            staff_id=request.staff_id,
            reservation_date=request.date,
            start_time=request.start_time,
            end_time=request.end_time
        )
        
        if existing_reservations:
            raise HTTPException(
                status_code=409,
                detail="指定された時間帯は既に予約済みです"
            )
        
        # ④ 予約を作成
        reservation_data = {
            "customer_name": request.customer_name,
            "customer_email": request.customer_email,
            "date": request.date.isoformat(),
            "start_time": request.start_time.strftime("%H:%M:%S"),
            "end_time": request.end_time.strftime("%H:%M:%S"),
            "staff": request.staff_id,
            "menu": request.menu_id,
            "status": ReservationStatus.CONFIRMED.value
        }
        
        try:
            result = await self.strapi_client.create_reservation(reservation_data)
            return result
        except Exception as e:
            # 予約作成失敗時のエラーハンドリング
            # 本来は TimeSlot のロックを解除すべきだが、
            # 簡略化のため省略（実運用では要実装）
            raise HTTPException(
                status_code=500,
                detail=f"予約の作成に失敗しました: {str(e)}"
            )
    
    async def cancel_reservation(self, reservation_id: int) -> Dict[str, Any]:
        """
        予約をキャンセルする
        
        Args:
            reservation_id: 予約ID
            
        Returns:
            キャンセルされた予約データ
        """
        try:
            result = await self.strapi_client.cancel_reservation(reservation_id)
            return result
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"予約のキャンセルに失敗しました: {str(e)}"
            )
    
    async def get_reservation(self, reservation_id: int) -> Dict[str, Any]:
        """
        予約情報を取得する
        
        Args:
            reservation_id: 予約ID
            
        Returns:
            予約データ
        """
        try:
            result = await self.strapi_client.get_reservation(reservation_id)
            return result
        except Exception as e:
            raise HTTPException(
                status_code=404,
                detail=f"予約が見つかりません: {str(e)}"
            )

