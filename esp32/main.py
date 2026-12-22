import time
import json
import network
from umqtt.simple import MQTTClient, MQTTException

import config
from hardware import HumidityDevice, count_numeric_recursive

# --- 系統狀態與參數 ---
settings = {
    "min_humidity": config.DEFAULT_MIN_HUMIDITY,
    "max_humidity": config.DEFAULT_MAX_HUMIDITY,
    "led_enabled": True,
}
status = {"state": "safe"}
device = HumidityDevice(config.DHT_PIN, config.LED_PINS)


def compute_backoff_ms(attempt):
    """計算重試退避毫秒數（上限 RETRY_MAX_MS），回傳整數毫秒。"""
    delay = config.RETRY_BASE_MS * (2 ** min(attempt, 3))
    return delay if delay < config.RETRY_MAX_MS else config.RETRY_MAX_MS


def on_message(topic, message):
    """解析 MQTT 控制指令並更新高低濕度門檻或 LED 開關。"""
    try:
        data = json.loads(message)
        min_h = float(data.get("min_humidity", settings["min_humidity"]))
        max_h = float(
            data.get(
                "max_humidity",
                data.get("humidity_threshold", settings["max_humidity"]),
            )
        )
        if not (0 <= min_h < max_h <= 100):
            raise ValueError("濕度上下限不合理")
        settings["min_humidity"] = min_h
        settings["max_humidity"] = max_h

        if "led_enabled" in data:
            settings["led_enabled"] = bool(data["led_enabled"])
        elif "mute" in data:
            settings["led_enabled"] = not bool(data["mute"])

        device.apply_command(status["state"], settings["led_enabled"])
        print(f"設定更新: {settings}")
    except (ValueError, TypeError, AttributeError) as error:
        print(f"指令格式錯誤: {error}")


def connect_wifi(timeout_s=10):
    """連線至 Wi-Fi，回傳是否連線成功。"""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(False)
    time.sleep_ms(300)
    wlan.active(True)
    if not wlan.isconnected():
        print("正在連線 Wi-Fi...")
        wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        for _ in range(timeout_s):
            if wlan.isconnected():
                break
            time.sleep(1)
    return wlan.isconnected()


def connect_mqtt():
    """建立 MQTT 連線、設定 LWT 遺囑並訂閱控制主題。"""
    client = MQTTClient(
        client_id=config.STUDENT_ID,
        server=config.BROKER_HOST,
        port=config.BROKER_PORT,
        user=config.MQTT_USER,
        password=config.MQTT_PASSWORD,
        keepalive=60,
    )
    client.set_last_will(config.TOPIC_STATUS, "offline", retain=True, qos=1)
    client.set_callback(on_message)
    client.connect()

    try:
        client.subscribe(config.TOPIC_CMD, qos=1)
        client.publish(config.TOPIC_STATUS, "online", retain=True, qos=1)
    except (OSError, MQTTException) as error:
        print(f"無法訂閱設定或發布狀態，仍會上傳資料: {error}")
    return client


def try_connect():
    """嘗試完成 Wi-Fi 與 MQTT 連線，失敗回傳 None。"""
    try:
        if not connect_wifi():
            raise OSError("Wi-Fi 未連線")
        client = connect_mqtt()
        print(f"已連上 Broker: {config.BROKER_HOST}")
        return client
    except (OSError, MQTTException) as error:
        print(f"連線失敗，稍後重試: {error}")
        return None


def drop(client):
    """安全中斷 MQTT 連線並回傳 None。"""
    try:
        client.disconnect()
    except (OSError, MQTTException):
        pass
    return None


def main():
    """執行定時量測、LED 燈號更新、MQTT 上報與退避重連。"""
    client = None
    retry_attempt = 0
    current_retry_ms = config.RETRY_BASE_MS
    last_read = time.ticks_ms() - config.PUBLISH_MS
    last_try = time.ticks_ms() - config.RETRY_BASE_MS

    while True:
        now = time.ticks_ms()

        if client is None and time.ticks_diff(now, last_try) >= current_retry_ms:
            last_try = now
            client = try_connect()
            if client is not None:
                retry_attempt = 0
                current_retry_ms = config.RETRY_BASE_MS
            else:
                retry_attempt += 1
                current_retry_ms = compute_backoff_ms(retry_attempt)

        if time.ticks_diff(now, last_read) >= config.PUBLISH_MS:
            last_read = now
            reading = device.read_sensor()
            status["state"] = device.decide(
                reading, settings["min_humidity"], settings["max_humidity"]
            )
            lit = device.apply_command(status["state"], settings["led_enabled"])

            payload = {
                "sid": config.STUDENT_ID,
                "temp": reading["t"],
                "hum": reading["h"],
                "min_humidity": settings["min_humidity"],
                "max_humidity": settings["max_humidity"],
                "state": status["state"],
                "led_lit": lit,
            }
            numeric_count = count_numeric_recursive(payload)
            print(f"{payload} | numeric_fields={numeric_count}")

            if client is not None:
                try:
                    client.publish(config.TOPIC_DATA, json.dumps(payload))
                except (OSError, MQTTException) as error:
                    print(f"發布失敗: {error}")
                    client = drop(client)

        if client is not None:
            try:
                client.check_msg()
            except (OSError, MQTTException) as error:
                print(f"接收失敗: {error}")
                client = drop(client)

        time.sleep_ms(100)


if __name__ == "__main__":
    main()