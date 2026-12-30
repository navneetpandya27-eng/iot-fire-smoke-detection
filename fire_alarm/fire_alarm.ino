#include <WiFi.h>
#include <WebServer.h>
#include "secrets.h"

const int MQ2 = 34, FLAME = 27, BUZZER = 26;
const int SMOKE_LIMIT = 1800;            // calibrate from Serial Monitor
WebServer server(80);
int smoke = 0;
bool flame = false, alarmOn = false;
unsigned long lastRead = 0;

void handleRoot() {
  String s = "<meta http-equiv=refresh content=2><h2>";
  s += alarmOn ? "DANGER" : "SAFE";
  s += "</h2><p>Smoke: " + String(smoke) + "</p><p>Flame: ";
  s += flame ? "YES" : "NO";
  server.send(200, "text/html", s);
}

void setup() {
  Serial.begin(115200);
  pinMode(FLAME, INPUT);
  pinMode(BUZZER, OUTPUT);
  WiFi.begin(WIFI_SSID, WIFI_PASS);      // alarm works even without WiFi
  server.on("/", handleRoot);
  server.begin();
}

void loop() {
  server.handleClient();
  if (millis() - lastRead < 500) return;
  lastRead = millis();
  smoke = analogRead(MQ2);
  flame = digitalRead(FLAME) == LOW;
  alarmOn = flame || smoke > SMOKE_LIMIT;
  digitalWrite(BUZZER, alarmOn);
  Serial.printf("smoke=%d flame=%d IP=%s\n", smoke, flame, WiFi.localIP().toString().c_str());
}
