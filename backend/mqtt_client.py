import json
import paho.mqtt.client as mqtt


BROKER = "localhost"
PORT = 1883


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="smart_home_backend"
)

# topic -> function(topic, payload_text)
_handlers = {}


def subscribe(topic: str, handler):
    """Register a function that is called whenever `topic` receives a message."""
    _handlers[topic] = handler

    if client.is_connected():
        client.subscribe(topic)


def _on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print("MQTT connection failed:", reason_code)
        return

    print("MQTT connected")

    # (Re)subscribe every time we connect, so it survives broker restarts
    for topic in _handlers:
        client.subscribe(topic)


def _on_message(client, userdata, msg):
    handler = _handlers.get(msg.topic)

    if handler is None:
        return

    try:
        handler(msg.topic, msg.payload.decode("utf-8"))
    except Exception as e:
        print(f"MQTT handler error on {msg.topic}: {e}")


client.on_connect = _on_connect
client.on_message = _on_message


def connect():
    client.connect(BROKER, PORT, 60)
    client.loop_start()


def publish(topic: str, payload, retain: bool = False):

    if isinstance(payload, dict):
        payload = json.dumps(payload)

    result = client.publish(topic, payload, retain=retain)

    if result.rc != mqtt.MQTT_ERR_SUCCESS:
        raise RuntimeError(
            f"MQTT publish failed: {result.rc}"
        )