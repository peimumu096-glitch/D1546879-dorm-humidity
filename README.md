# 宿舍溫濕度監控與遠端告警系統

以 ESP32、DHT11、三色 RGB LED、MQTT 與 Node-RED 建構的宿舍防潮監控原型，支援遠端調整高濕門檻與燈號開關。

## 解決的情境（使用者故事）
身為宿舍住戶，我希望在房間濕度超出安全範圍時能透過燈號與網頁儀表板收到即時提醒，並能從遠端調整門檻與開關燈號。

## 硬體清單（Bill of Materials）與接線表
- ESP32 開發板（MicroPython v1.29.0）
- DHT11 溫濕度感測器：`DATA` -> `GPIO4`
- 共陰極 RGB LED（含限流電阻）：`safe` -> `GPIO22`、`high` -> `GPIO23`、`error` -> `GPIO21`

## 系統架構圖、裝置爆炸圖
- 系統架構圖：`./slides/architecture.png`
- 裝置爆炸圖：`./slides/exploded_view.png`

## MQTT Topic 規劃表
| 方向 | Topic | QoS / 機制 | 說明 |
| :--- | :--- | :--- | :--- |
| 資料上報 | `D1546879/aita/esp32/table` | QoS 0 / 每 5 秒 | JSON 溫濕度、門檻與狀態 |
| 遠端控制 | `D1546879/aita/esp32/cmd` | QoS 1 | 調整高低濕度門檻與 LED 開關 |
| 上下線狀態 | `D1546879/aita/esp32/status` | QoS 1 + Retain + LWT | `online` / `offline` 遺囑訊息 |

## 安裝與執行步驟
1. 複製 `wifi_config.example.py` 為 `wifi_config.py`（本機使用，已列入 `.gitignore`），將 `esp32/config.py`、`esp32/hardware.py`、`esp32/main.py` 上傳至 ESP32。
2. 執行 CLI 驗證與檔案輸出：
   ```bash
   uv sync
   uv run src/main.py