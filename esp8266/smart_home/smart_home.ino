#include <ESP8266WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>


// ==========================
// WIFI  (put your own values)
// ==========================

const char* WIFI_SSID = "Redmi 13";
const char* WIFI_PASS = "hibahiba.";


// ==========================
// MQTT  (your PC's local IP, not localhost)
// ==========================

const char* BROKER = "172.25.44.46";
const int   BROKER_PORT = 1883;


// ==========================
// PINS
// ==========================

#define PIN_DHT    D5
#define PIN_PIR    D6
#define PIN_LIGHT  D2     // LED
#define PIN_FAN    D0     // relay IN  (try D0 if the relay never clicks)


// ==========================
// OUTPUT SETTINGS
// ==========================

#define RELAY_ACTIVE_LOW true    // blue relay modules: LOW = relay ON
#define RELAY_SELFTEST   true    // relay clicks ON then OFF at boot


// ==========================
// TOPICS
// ==========================

const char* TOPIC_LIGHT_SET   = "home/bedroom/light1/set";
const char* TOPIC_LIGHT_STATE = "home/bedroom/light1/state";
const char* TOPIC_FAN_SET     = "home/livingroom/fan/set";
const char* TOPIC_FAN_STATE   = "home/livingroom/fan/state";
const char* TOPIC_TEMP        = "home/livingroom/temperature";
const char* TOPIC_HUM         = "home/livingroom/humidity";
const char* TOPIC_PRESENCE    = "home/livingroom/presence";


// ==========================
// OBJECTS / STATE
// ==========================

DHT dht(PIN_DHT, DHT11);
WiFiClient wifi;
PubSubClient mqtt(wifi);

bool lightOn = false;
bool fanOn = false;
bool lastPresence = false;
unsigned long lastSend = 0;


// ==========================
// OUTPUTS
// ==========================

void applyOutputs()
{
    digitalWrite(PIN_LIGHT, lightOn ? HIGH : LOW);

    bool level = RELAY_ACTIVE_LOW ? !fanOn : fanOn;
    digitalWrite(PIN_FAN, level ? HIGH : LOW);

    Serial.print("Light=");
    Serial.print(lightOn ? "ON" : "OFF");
    Serial.print("  Fan=");
    Serial.print(fanOn ? "ON" : "OFF");
    Serial.print("  (fan pin level: ");
    Serial.print(level ? "HIGH" : "LOW");
    Serial.println(")");
}


// ==========================
// PUBLISH
// ==========================

void publishStates()
{
    mqtt.publish(TOPIC_LIGHT_STATE, lightOn ? "ON" : "OFF", true);
    mqtt.publish(TOPIC_FAN_STATE,   fanOn   ? "ON" : "OFF", true);
}

void publishPresence()
{
    mqtt.publish(TOPIC_PRESENCE, lastPresence ? "ON" : "OFF");
}

void sendSensors()
{
    float t = dht.readTemperature();
    float h = dht.readHumidity();

    if (!isnan(t))
    {
        char buf[10];
        dtostrf(t, 1, 2, buf);
        mqtt.publish(TOPIC_TEMP, buf);
    }

    if (!isnan(h))
    {
        char buf[10];
        dtostrf(h, 1, 2, buf);
        mqtt.publish(TOPIC_HUM, buf);
    }

    publishPresence();
}


// ==========================
// MQTT CALLBACK
// ==========================

void onMessage(char* topic, byte* payload, unsigned int len)
{
    String t = topic;
    String msg;

    for (unsigned int i = 0; i < len; i++)
    {
        msg += (char)payload[i];
    }

    msg.trim();
    msg.toUpperCase();

    Serial.println("Received: " + t + " = " + msg);

    if (msg != "ON" && msg != "OFF") return;

    bool on = (msg == "ON");

    if (t == TOPIC_LIGHT_SET)
    {
        lightOn = on;
        applyOutputs();
        publishStates();
    }
    else if (t == TOPIC_FAN_SET)
    {
        fanOn = on;
        applyOutputs();
        publishStates();
    }
}


// ==========================
// CONNECTIONS
// ==========================

void connectWifi()
{
    Serial.print("WiFi");

    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASS);

    while (WiFi.status() != WL_CONNECTED)
    {
        delay(400);
        Serial.print(".");
    }

    Serial.println(" connected, IP " + WiFi.localIP().toString());
}

void connectMqtt()
{
    while (!mqtt.connected())
    {
        Serial.print("MQTT... ");

        String id = "esp8266-" + String(ESP.getChipId(), HEX);

        if (mqtt.connect(id.c_str()))
        {
            Serial.println("OK");

            mqtt.subscribe(TOPIC_LIGHT_SET);
            mqtt.subscribe(TOPIC_FAN_SET);

            publishStates();
        }
        else
        {
            Serial.println("failed, code " + String(mqtt.state()));
            delay(2000);
        }
    }
}


// ==========================
// SETUP
// ==========================

void setup()
{
    Serial.begin(115200);
    delay(200);

    pinMode(PIN_PIR, INPUT);
    pinMode(PIN_LIGHT, OUTPUT);
    pinMode(PIN_FAN, OUTPUT);

    applyOutputs();               // everything OFF at boot

    if (RELAY_SELFTEST)
    {
        Serial.println("Relay self-test: you should hear a click ON then OFF");
        fanOn = true;
        applyOutputs();
        delay(1000);
        fanOn = false;
        applyOutputs();
        delay(300);
    }

    dht.begin();
    connectWifi();

    mqtt.setServer(BROKER, BROKER_PORT);
    mqtt.setCallback(onMessage);
}


// ==========================
// LOOP
// ==========================

void loop()
{
    if (WiFi.status() != WL_CONNECTED) connectWifi();
    if (!mqtt.connected()) connectMqtt();

    mqtt.loop();

    // Presence: publish immediately when it changes
    bool presence = digitalRead(PIN_PIR);

    if (presence != lastPresence)
    {
        lastPresence = presence;
        publishPresence();
    }

    // Sensors every 5 s
    if (millis() - lastSend > 5000)
    {
        lastSend = millis();
        sendSensors();
    }
}