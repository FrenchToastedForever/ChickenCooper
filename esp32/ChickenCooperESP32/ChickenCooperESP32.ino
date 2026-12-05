#include <WiFi.h>
#include <WebServer.h>

// Wi-Fi credentials - update these for your network before uploading.
const char* WIFI_SSID = "Potato";
const char* WIFI_PASSWORD = "Jump!ngJ3llyBean1";

constexpr uint16_t SERVER_PORT = 80;

// GPIO 2 is the standard ESP32 DevKit onboard LED.
// Flip LED_ON / LED_OFF if your board uses an active-low LED.
#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif
constexpr int LED_PIN = LED_BUILTIN;
constexpr int LED_ON = HIGH;
constexpr int LED_OFF = LOW;

constexpr unsigned long BLINK_ON_MS = 200;
constexpr unsigned long BLINK_OFF_MS = 200;
constexpr unsigned long SEQUENCE_GAP_MS = 500;
constexpr unsigned long WIFI_RECONNECT_INTERVAL_MS = 10000;

WebServer server(SERVER_PORT);

int blinksRemaining = 0;
int pendingBlinks = 0;
bool ledIsOn = false;
bool inSequenceGap = false;
bool doorClosed = false;
unsigned long lastLedChangeMs = 0;
unsigned long lastWifiCheckMs = 0;

void queueBlinks(int count) {
  if (count <= 0) {
    return;
  }

  if (blinksRemaining == 0 && !inSequenceGap) {
    blinksRemaining = count;
    digitalWrite(LED_PIN, LED_ON);
    ledIsOn = true;
    lastLedChangeMs = millis();
  } else {
    pendingBlinks = count;
  }
}

void updateLed() {
  unsigned long now = millis();

  if (inSequenceGap) {
    if (now - lastLedChangeMs >= SEQUENCE_GAP_MS) {
      inSequenceGap = false;
      if (pendingBlinks > 0) {
        int next = pendingBlinks;
        pendingBlinks = 0;
        queueBlinks(next);
      }
    }
    return;
  }

  if (blinksRemaining <= 0) {
    return;
  }

  if (ledIsOn) {
    if (now - lastLedChangeMs >= BLINK_ON_MS) {
      digitalWrite(LED_PIN, LED_OFF);
      ledIsOn = false;
      lastLedChangeMs = now;
      blinksRemaining--;
      if (blinksRemaining == 0) {
        inSequenceGap = true;
      }
    }
  } else {
    if (now - lastLedChangeMs >= BLINK_OFF_MS) {
      digitalWrite(LED_PIN, LED_ON);
      ledIsOn = true;
      lastLedChangeMs = now;
    }
  }
}

String escapeJson(const String& input) {
  String escaped;
  escaped.reserve(input.length());
  for (size_t i = 0; i < input.length(); ++i) {
    char c = input[i];
    switch (c) {
      case '"':
        escaped += "\\\"";
        break;
      case '\\':
        escaped += "\\\\";
        break;
      case '\b':
        escaped += "\\b";
        break;
      case '\f':
        escaped += "\\f";
        break;
      case '\n':
        escaped += "\\n";
        break;
      case '\r':
        escaped += "\\r";
        break;
      case '\t':
        escaped += "\\t";
        break;
      default:
        if (static_cast<unsigned char>(c) >= 0x20) {
          escaped += c;
        }
        break;
    }
  }
  return escaped;
}

void sendCommandStatus(int httpCode, bool ok, const String& cmd, const char* status, const String& error = "") {
  String body = "{\"ok\":";
  body += (ok ? "true" : "false");
  body += ",\"command\":\"";
  body += escapeJson(cmd);
  body += "\",\"status\":\"";
  body += escapeJson(status);
  body += "\",\"door_closed\":";
  body += (doorClosed ? "true" : "false");
  if (error.length() > 0) {
    body += ",\"error\":\"";
    body += escapeJson(error);
    body += "\"";
  }
  body += "}";
  server.send(httpCode, "application/json", body);
}

void handleRoot() {
  server.send(
      200,
      "text/plain",
      "ChickenCooper ESP32 ready. Use /command?cmd=OPEN_DOOR or /command?cmd=CLOSE_DOOR");
}

void handleCommand() {
  if (!server.hasArg("cmd")) {
    sendCommandStatus(400, false, "", "ERROR", "Missing 'cmd' parameter");
    return;
  }

  String cmd = server.arg("cmd");
  cmd.trim();
  Serial.printf("Received command: %s\n", cmd.c_str());

  if (cmd == "OPEN_DOOR") {
    // TODO: replace with door-open actuator logic
    bool opened = true;
    queueBlinks(1);
    if (opened) {
      doorClosed = false;
      sendCommandStatus(200, true, cmd, "OPEN");
    } else {
      sendCommandStatus(500, false, cmd, "OPEN_FAILED", "Failed to open door");
    }
  } else if (cmd == "CLOSE_DOOR") {
    // TODO: replace with door-close actuator logic
    bool closed = true;
    queueBlinks(2);
    if (closed) {
      doorClosed = true;
      sendCommandStatus(200, true, cmd, "CLOSED");
    } else {
      sendCommandStatus(500, false, cmd, "CLOSE_FAILED", "Failed to close door");
    }
  } else {
    sendCommandStatus(400, false, cmd, "ERROR", "Unknown command");
  }
}

void connectToWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("Connected! ESP32 base URL: http://");
  Serial.println(WiFi.localIP());
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LED_OFF);

  Serial.begin(115200);
  delay(200);

  connectToWiFi();

  server.on("/", HTTP_GET, handleRoot);
  server.on("/command", HTTP_GET, handleCommand);
  server.onNotFound([]() {
    sendCommandStatus(404, false, "", "ERROR", "Not found");
  });

  server.begin();
  Serial.println("HTTP server started.");
}

void loop() {
  server.handleClient();
  updateLed();

  unsigned long now = millis();
  if (now - lastWifiCheckMs >= WIFI_RECONNECT_INTERVAL_MS) {
    lastWifiCheckMs = now;
    if (WiFi.status() != WL_CONNECTED) {
      Serial.println("Wi-Fi disconnected, attempting reconnect...");
      WiFi.reconnect();
    }
  }
}
