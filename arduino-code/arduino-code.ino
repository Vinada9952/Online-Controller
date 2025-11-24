#include <Arduino.h>
#include <ESP32Servo.h> 
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

uint8_t pitchServoVal = 100;

#define pitchMoveSpeed 8
#define yawMoveSpeed 90
#define yawStopSpeed 90
#define rollMoveSpeed 90
#define rollStopSpeed 90

uint16_t yawPrecision = 150;
#define rollPrecision 158

#define pitchMax 150
#define pitchMin 33


#define left 0x8
#define right 0x5A
#define up 0x18
#define down 0x52
#define ok 0x1C
#define cmd1 0x45
#define cmd2 0x46
#define cmd3 0x47
#define cmd4 0x44
#define cmd5 0x40
#define cmd6 0x43
#define cmd7 0x7
#define cmd8 0x15
#define cmd9 0x9
#define cmd0 0x19
#define star 0x16
#define hashtag 0xD

#define WIFI_SSID "wifi ssid here"
#define WIFI_PASS "wifi password here"
#define URL "http://192.168.0.110:9952/getcommand"


Servo yawServo;
Servo pitchServo;
Servo rollServo;

void setup() {
  Serial.begin(9600);
  yawServo.attach(5);
  pitchServo.attach(4);
  rollServo.attach(18);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("WiFi connection");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.print("\nConnected  IP: ");
  Serial.println(WiFi.localIP());

  homeServos();
}

void leftMove(uint8_t moves) {
  for (uint8_t i = 0; i < moves; i++) {
    yawServo.write(yawStopSpeed + yawMoveSpeed);
    delay(yawPrecision);
    yawServo.write(yawStopSpeed);
    delay(5);
  }
}

void rightMove(uint8_t moves) {
  for (uint8_t i = 0; i < moves; i++) {
    yawServo.write(yawStopSpeed - yawMoveSpeed);
    delay(yawPrecision);
    yawServo.write(yawStopSpeed);
    delay(5);
  }
}

void upMove(uint8_t moves) {
  for (uint8_t i = 0; i < moves; i++) {
    if ((pitchServoVal + pitchMoveSpeed) < pitchMax) {
      pitchServoVal = pitchServoVal + pitchMoveSpeed;
      pitchServo.write(pitchServoVal);
      delay(50);
    }
  }
}

void downMove(uint8_t moves) {
  for (uint8_t i = 0; i < moves; i++) {
    if ((pitchServoVal - pitchMoveSpeed) > pitchMin) {
      pitchServoVal = pitchServoVal - pitchMoveSpeed;
      pitchServo.write(pitchServoVal);
      delay(50);
    }
  }
}

void fire() {
  // lcd.clear();
  // lcd.setCursor(4, 0);
  // lcd.print("!FIRE!");
  rollServo.write(rollStopSpeed + rollMoveSpeed);
  delay(rollPrecision);
  rollServo.write(rollStopSpeed);
  delay(5);
  // lcd.clear();
}

void fireAll() {
  // lcd.clear();
  // lcd.setCursor(3, 0);
  // lcd.print("!FIRE ALL!");
  rollServo.write(rollStopSpeed + rollMoveSpeed);
  delay(rollPrecision * 12);
  rollServo.write(rollStopSpeed);
  delay(5);
  // lcd.clear();
}

void homeServos() {
  yawServo.write(yawStopSpeed);
  delay(20);
  rollServo.write(rollStopSpeed);
  delay(100);
  pitchServo.write(100);
  delay(100);
  pitchServoVal = 100;
}

void executeAction(uint16_t command) {
  switch (command) {

    case up:
      upMove(1);
      break;

    case down:
      downMove(1);
      break;

    case left:
      leftMove(1);
      break;

    case right:
      rightMove(1);
      break;

    case ok:
      fire();
      break;

    case star:
      fireAll();
      delay(50);
      break;

    // case hashtag:
    //   setAutoMode();
    //   break;

    case cmd0:
      yawPrecision = 50;
      break;

    case cmd1:
      yawPrecision = 100;
      break;

    case cmd2:
      yawPrecision = 150;
      break;

    case cmd3:
      yawPrecision = 200;
      break;

    case cmd4:
      yawPrecision = 250;
      break;

    case cmd5:
      yawPrecision = 300;
      break;

    case cmd6:
      yawPrecision = 350;
      break;

    case cmd7:
      yawPrecision = 400;
      break;

    case cmd8:
      yawPrecision = 450;
      break;

    case cmd9:
      yawPrecision = 500;
      break;
  }
}



void loop() {
  HTTPClient http;
  http.begin(URL);
  http.addHeader("Content-Type", "application/json");
  int code = http.GET();

  if (code > 0) {
    String payload = http.getString();

    StaticJsonDocument<1024> resp;
    DeserializationError err = deserializeJson(resp, payload);
    if (!err) {
      if (resp.containsKey("speed")) {
        yawPrecision = map( resp["speed"], 0, 100, 0, 500 );
        Serial.print( "speed : " );
        Serial.println( map( resp["speed"], 0, 100, 0, 500 ) );
      }
      if (resp.containsKey("command")) {
        executeAction(resp["command"]);
      }
    } else {
      Serial.print("Error JSON parsing: ");
      Serial.println(err.f_str());
    }
  } else {
    Serial.printf("GET Error: %s\n", http.errorToString(code).c_str());
  }
  http.end();
  delay( 100 );
}