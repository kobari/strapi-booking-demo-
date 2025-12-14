from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
from app.models import ReservationRequest
from app.services import ReservationService


app = FastAPI(
    title="予約管理 API",
    description="Strapi + FastAPI による予約管理システム",
    version="1.0.0"
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 本番環境では適切に設定すること
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_reservation_service() -> ReservationService:
    """ReservationService の依存性注入"""
    return ReservationService()


@app.get("/")
async def root():
    """ヘルスチェック"""
    return {
        "message": "予約管理 API",
        "status": "healthy"
    }


@app.post("/api/reservations", response_model=Dict[str, Any])
async def create_reservation(
    request: ReservationRequest,
    service: ReservationService = Depends(get_reservation_service)
):
    """
    予約を作成する
    
    TimeSlot ロック方式による同時予約防止機能付き
    
    Args:
        request: 予約リクエスト
        
    Returns:
        作成された予約データ
        
    Raises:
        HTTPException 404: TimeSlot が見つからない
        HTTPException 409: 予約が重複している
        HTTPException 500: 予約作成に失敗
    """
    result = await service.create_reservation(request)
    return result


@app.get("/api/reservations/{reservation_id}", response_model=Dict[str, Any])
async def get_reservation(
    reservation_id: int,
    service: ReservationService = Depends(get_reservation_service)
):
    """
    予約情報を取得する
    
    Args:
        reservation_id: 予約ID
        
    Returns:
        予約データ
        
    Raises:
        HTTPException 404: 予約が見つからない
    """
    result = await service.get_reservation(reservation_id)
    return result


@app.put("/api/reservations/{reservation_id}/cancel", response_model=Dict[str, Any])
async def cancel_reservation(
    reservation_id: int,
    service: ReservationService = Depends(get_reservation_service)
):
    """
    予約をキャンセルする
    
    Args:
        reservation_id: 予約ID
        
    Returns:
        キャンセルされた予約データ
        
    Raises:
        HTTPException 500: キャンセルに失敗
    """
    result = await service.cancel_reservation(reservation_id)
    return result


@app.get("/health")
async def health_check():
    """ヘルスチェックエンドポイント"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

