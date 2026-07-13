#include <ESP32Servo.h>

Servo myServo;

const int servoPin = 18;

void setup() {

  Serial.begin(115200);

  myServo.setPeriodHertz(50);
  myServo.attach(servoPin, 500, 2400);

  myServo.write(0);
}

void loop() {

  if (Serial.available()) {

    char data = Serial.read();

    if (data == '1') {

      myServo.write(180);

    }

    else if (data == '0') {

      myServo.write(0);

    }

  }

}