from datetime import datetime
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import uvicorn

app = FastAPI(title='EC2 Demo')


# --- 데이터 모델 -------
class SensorReading(BaseModel):
    device_id: str = Field(..., example="sensor-001")
    temperature: float = Field(..., example=25.3, description="섭씨 온도")
    humidity: float = Field(..., example=60.2, description="습도 %")
    light: int = Field(..., example=512, description="조도 (0-1023)")

class SensorRecord(SensorReading):
    timestamp: datetime

# 인메모리 저장소 => DB 연결
readings: List[SensorRecord] = []


# ------ 엔드포인트 -------------
@app.get("/")
def root():
    return {
        "message": "Hello from EC2!",
        "service": "AIoT Sensor API",
        "deployed_on": "AWS EC2 (Ubuntu 24.04)",
        "timestamp": datetime.now().isoformat(),
    }

@app.get("/health")
# 헬스 체크 엔드포인트(서버 정상 여부 확인)
def health():
    return {"status": "ok", "readings_count": len(readings)}


@app.get("/sensors", response_model=List[SensorRecord])
# 센서 데이터 조회 API => 요청
def get_sensors(limit: int = 10):
    return readings[-limit:]


@app.post("/sensors", response_model=SensorRecord, status_code=201)
# 클라이언트한테 데이터를 받아 저장 => (요청 JSON => 자동 변환)
def add_sensor(reading: SensorReading):

    # 간단한 유효성 검사
    if not (-50 <= reading.temperature <= 100):
        raise HTTPException(400, "temperature out of range")
    if not (0 <= reading.humidity <= 100):
        raise HTTPException(400, "humidity out of range")

    record = SensorRecord(
        **reading.model_dump(),
        timestamp=datetime.now(),
    )
    readings.append(record)
    return record

@app.get("/stats")
# 통계 계산
def stats():
    if not readings:
        return {"message": "no data yet"}

    temps = [r.temperature for r in readings]
    hums = [r.humidity for r in readings]
    return {
        "count": len(readings),
        "temperature": {
            "avg": round(sum(temps) / len(temps), 2),
            "min": min(temps),
            "max": max(temps),
        },
        "humidity": {
            "avg": round(sum(hums) / len(hums), 2),
            "min": min(hums),
            "max": max(hums),
        },
    }


if __name__ == '__main__':
    uvicorn.run(app, 
                host='0.0.0.0', 
                port=8001, 
                reload=False)