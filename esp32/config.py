try:
    import wifi_config as cfg  # type: ignore
except ImportError:
    cfg = None


def get_config(names, default=None):
    """依候選名稱從 wifi_config 取得設定，找不到則回傳預設值。"""
    if cfg is not None:
        for name in names:
            if hasattr(cfg, name):
                return getattr(cfg, name)
    return default


# --- 基本與連線設定 ---
STUDENT_ID = get_config(("STUDENT_ID",), "D1546879")
WIFI_SSID = get_config(("WIFI_SSID",), "risheng")
WIFI_PASSWORD = get_config(("WIFI_PASSWORD", "WIFI_PASS"), "12345678")

BROKER_HOST = get_config(("BROKER_HOST", "BROKER_IP"), "mqtt.clearsky.idv.tw")
BROKER_PORT = get_config(("BROKER_PORT",), 1883)
MQTT_USER = get_config(("MQTT_USER", "BROKER_USER"), "aita")
MQTT_PASSWORD = get_config(("MQTT_PASSWORD", "BROKER_PASSWORD"), "AITAb109")

BASE = STUDENT_ID + "/aita/esp32"
TOPIC_DATA = BASE + "/table"     # 對應 Node-RED 訂閱主題
TOPIC_CMD = BASE + "/cmd"        # 接收遠端控制指令
TOPIC_STATUS = BASE + "/status"  # 裝置上下線狀態 (LWT)

PUBLISH_MS = 5000
RETRY_BASE_MS = 5000
RETRY_MAX_MS = 30000

# --- 硬體腳位設定 ---
DHT_PIN = get_config(("DHT_PIN",), 4)
LED_PINS = get_config(
    ("LED_PINS",),
    {"safe": 22, "high": 23, "error": 21},  # 正常 / 太高 / 異常(<40%或讀不到)
)

# --- 預設門檻 ---
DEFAULT_MIN_HUMIDITY = float(get_config(("MIN_HUMIDITY",), 40.0))
DEFAULT_MAX_HUMIDITY = float(get_config(("MAX_HUMIDITY",), 70.0))