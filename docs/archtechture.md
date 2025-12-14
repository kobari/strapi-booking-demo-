# Strapi + FastAPI 予約管理 設計ドキュメント

## 1. 目的
本ドキュメントは、**Strapi（Headless CMS）と FastAPI を組み合わせた予約管理システム**の設計・実装指針をまとめたものです。

- 管理画面・CRUD：Strapi
- 業務ロジック・同時予約制御：FastAPI

PoC から本番運用までスケール可能な構成を前提とします。

---

## 2. 全体アーキテクチャ

```
[ Web / Mobile App ]
        ↓
[ FastAPI ]  ← 予約可否判定 / ロック / トランザクション
        ↓
[ Strapi ]   ← 管理画面 / マスタ / CRUD
        ↓
[ PostgreSQL ]
```

### 役割分担

| コンポーネント | 役割 |
|---|---|
| Strapi | 管理画面、マスタ管理、予約データ保存 |
| FastAPI | 空き時間計算、同時予約防止、業務ロジック |
| DB | トランザクション・ロック保証 |

---

## 3. Strapi コンテンツタイプ設計

### 3.1 Store（店舗）

| フィールド | 型 |
|---|---|
| name | Text |
| address | Text |
| open_time | Time |
| close_time | Time |

---

### 3.2 Staff（スタッフ）

| フィールド | 型 |
|---|---|
| name | Text |
| store | Relation(Store) |
| working_days | JSON |

---

### 3.3 Menu（メニュー）

| フィールド | 型 |
|---|---|
| name | Text |
| duration_min | Number |
| price | Number |

---

### 3.4 TimeSlot（予約枠）
※ 事前生成方式

| フィールド | 型 |
|---|---|
| date | Date |
| start_time | Time |
| end_time | Time |
| staff | Relation(Staff) |
| is_available | Boolean |

---

### 3.5 Reservation（予約）

| フィールド | 型 |
|---|---|
| customer_name | Text |
| customer_email | Email |
| date | Date |
| start_time | Time |
| end_time | Time |
| staff | Relation(Staff) |
| menu | Relation(Menu) |
| status | Enum(pending / confirmed / canceled) |

---

## 4. FastAPI 実装例（予約確定 API）

```python
from fastapi import FastAPI, HTTPException
import requests

app = FastAPI()

STRAPI_URL = "http://strapi:1337/api"
STRAPI_TOKEN = "YOUR_TOKEN"

headers = {
    "Authorization": f"Bearer {STRAPI_TOKEN}"
}

@app.post("/reserve")
def reserve(payload: dict):
    # ① 既存予約チェック
    res = requests.get(
        f"{STRAPI_URL}/reservations",
        headers=headers,
        params={
            "filters[staff][id][$eq]": payload["staff_id"],
            "filters[date][$eq]": payload["date"],
            "filters[start_time][$lt]": payload["end_time"],
            "filters[end_time][$gt]": payload["start_time"],
            "filters[status][$ne]": "canceled",
        },
    )

    if res.json()["meta"]["pagination"]["total"] > 0:
        raise HTTPException(status_code=409, detail="Time slot already booked")

    # ② 予約作成
    create = requests.post(
        f"{STRAPI_URL}/reservations",
        headers=headers,
        json={"data": payload},
    )

    return create.json()
```

---

## 5. TimeSlot 自動生成バッチ設計

### 方針
- 毎日 or 毎週、将来 N 日分の枠を自動生成
- 管理者の手動作業を削減

---

### Strapi Cron 実装例

```js
module.exports = {
  bootstrap({ strapi }) {
    strapi.cron.add({
      generateSlots: {
        task: async () => {
          const staffs = await strapi.entityService.findMany(
            "api::staff.staff"
          );

          for (const staff of staffs) {
            for (let d = 0; d < 7; d++) {
              const date = new Date();
              date.setDate(date.getDate() + d);

              for (let hour = 10; hour < 18; hour++) {
                await strapi.entityService.create(
                  "api::time-slot.time-slot",
                  {
                    data: {
                      date,
                      start_time: `${hour}:00`,
                      end_time: `${hour + 1}:00`,
                      staff: staff.id,
                      is_available: true,
                    },
                  }
                );
              }
            }
          }
        },
        options: { rule: "0 0 * * *" },
      },
    });
  },
};
```

---

## 6. 同時予約防止（ロック戦略）

### レベル1：論理チェック（最小構成）
- 既存予約の有無を確認してから作成
- 高負荷時は競合の可能性あり

---

### レベル2：DB トランザクション

```sql
BEGIN;

SELECT * FROM reservations
WHERE staff_id = 1
AND date = '2025-01-01'
AND start_time < '11:00'
AND end_time > '10:00'
FOR UPDATE;

-- 問題なければ INSERT
COMMIT;
```

---

### レベル3：TimeSlot ロック（推奨）

```sql
UPDATE time_slots
SET is_available = false
WHERE id = :slot_id
AND is_available = true;
```

- 更新件数 = 1 → 成功
- 更新件数 = 0 → 他で確保済み

---

## 7. 推奨構成まとめ

| 規模 | 構成 |
|---|---|
| PoC | Strapi + TimeSlot |
| 小〜中規模 | Strapi + FastAPI + TimeSlot |
| 大規模 | FastAPI 主導 + DB ロック |

---

## 8. まとめ

- **Strapi**：管理画面・マスタ・データ保存
- **FastAPI**：予約可否判定・同時予約制御
- **TimeSlot 事前生成**：最も安定した設計
- **ロック戦略必須**：本番運用では必須要件

本構成は PoC から本番まで段階的にスケール可能な設計です。

