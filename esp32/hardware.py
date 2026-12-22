import time
import dht  # type: ignore
from machine import Pin  # type: ignore


class HumidityDevice:
    """封裝 DHT11 溫濕度感測器與狀態 LED 的硬體控制類別。"""

    def __init__(self, dht_pin, led_pins):
        """初始化感測器與 LED 腳位，預設全部熄滅。"""
        self.sensor = dht.DHT11(Pin(dht_pin))
        self.leds = {name: Pin(pin, Pin.OUT) for name, pin in led_pins.items()}
        for led in self.leds.values():
            led.value(0)
        self.history = []
        time.sleep(2)

    def read_sensor(self):
        """讀取 DHT11 溫濕度，失敗時以 None 保留結構避免中斷。"""
        data = {"t": None, "h": None}
        try:
            self.sensor.measure()
            data["t"] = self.sensor.temperature()
            data["h"] = self.sensor.humidity()
        except OSError as error:
            print(f"DHT11 讀取失敗: {error}")
        return data

    def decide(self, reading, min_humidity, max_humidity):
        """依近 5 筆有效濕度平均值判斷 safe / high / error。"""
        hum = reading["h"]
        if hum is None:
            return "error"

        self.history.append(hum)
        if len(self.history) > 5:
            self.history.pop(0)

        avg_hum = sum(self.history) / len(self.history)
        if avg_hum < min_humidity:
            return "error"
        if avg_hum > max_humidity:
            return "high"
        return "safe"

    def apply_command(self, state, led_enabled=True):
        """依目前濕度狀態更新 LED 燈號，回傳亮燈數量。"""
        lit_count = 0
        for name, led in self.leds.items():
            on = led_enabled and (name == state)
            led.value(1 if on else 0)
            if on:
                lit_count += 1
        return lit_count


def count_numeric_recursive(node, depth=0, max_depth=5):
    """遞迴統計巢狀 dict/list 中的數值欄位數量（終止條件：達深度上限或非容器）。"""
    if depth >= max_depth:
        return 0
    if isinstance(node, dict):
        return sum(count_numeric_recursive(v, depth + 1, max_depth) for v in node.values())
    if isinstance(node, list):
        return sum(count_numeric_recursive(v, depth + 1, max_depth) for v in node)
    if isinstance(node, (int, float)) and not isinstance(node, bool):
        return 1
    return 0