#include <AccelStepper.h>
#include <Servo.h>

#define MotorInterfaceType 1

AccelStepper stepperX(MotorInterfaceType, 4, 3); // Pin Step 4, Dir 3
AccelStepper stepperY(MotorInterfaceType, 6, 5); // Pin Step 6, Dir 5

Servo capit; 
const int pinServo = 7; 

#define IN1 9  
#define IN2 8  
#define ENA 10 

/* 
Perlu testing lebih lanjut agar lebih presisi 
atau tahu persis 1 step berapa mm
*/ 
const float STEPS_PER_MM_X = 3;
const float STEPS_PER_MM_Y = 5; 

void setup() {
  Serial.begin(115200); 

  stepperX.setMaxSpeed(1000); 
  stepperX.setAcceleration(50);
  stepperX.setSpeed(200); 
  stepperY.setMaxSpeed(1000); 
  stepperY.setAcceleration(50);
  stepperY.setSpeed(200);  

  capit.attach(pinServo); 
  capit.write(70);
  delay(4000);
  capit.write(100);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(ENA, OUTPUT);
  
  Serial.println("Arduino Siap Bos! Menunggu perintah Python");
}

void loop() {
  if (Serial.available() > 0) {
    String pesan = Serial.readStringUntil('\n'); 
    pesan.trim();
    
    int koma1 = pesan.indexOf(',');
    int koma2 = pesan.indexOf(',', koma1 + 1);
    
    String perintah = pesan.substring(0, koma1);
    int targetX = pesan.substring(koma1 + 1, koma2).toInt();
    int targetY = pesan.substring(koma2 + 1).toInt();
    
    eksekusiGerakan(perintah, targetX, targetY);
  }
}

void eksekusiGerakan(String perintah, int x_mm, int y_mm) {
  
  long step_x = x_mm * STEPS_PER_MM_X;
  long step_y = y_mm * STEPS_PER_MM_Y;
  
  stepperX.moveTo(step_x);
  stepperY.moveTo(step_y);
  
  while (stepperX.distanceToGo() != 0 || stepperY.distanceToGo() != 0) {
    stepperX.run();
    stepperY.run();
  }
  
  if (perintah == "PICK") {
    capit.write(70); 
    delay(1000);
    
    digitalWrite(IN1, HIGH); 
    digitalWrite(IN2, LOW); 
    analogWrite(ENA, 50); 
    delay(5000);
    
    digitalWrite(IN1, LOW); 
    digitalWrite(IN2, LOW); 
    digitalWrite(ENA, LOW); 
    
  } else if (perintah == "DROP") {
    digitalWrite(IN1, LOW); 
    digitalWrite(IN2, HIGH); 
    analogWrite(ENA, 50); 
    delay(5000);


    capit.write(100); 
    delay(1000);
  
  }

  Serial.println("DONE");
}
