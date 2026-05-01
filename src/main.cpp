#include <Arduino.h>
#include "svm_model.h"

// TinyML Model nesnesi
Eloquent::ML::Port::SVM model;

// LED Pin tanımlamaları (3 Sınıf İçin 3 LED)
const int greenLED = 8;   // Sınıf 0: Boşta
const int yellowLED = 9; // Sınıf 1: Web / Günlük Kullanım
const int redLED = 10;    // Sınıf 2: Model Eğitimi / Yüksek Yük

float features[4]; // [CPU, RAM, GPU, VRAM]
unsigned long lastDataTime = 0;
const unsigned long timeoutLimit = 2000; // 2 saniye veri gelmezse kapat

void updateLEDs(int predictedClass);
void allLEDsOff();

void setup() {
  Serial.begin(115200);
  
  pinMode(greenLED, OUTPUT);
  pinMode(yellowLED, OUTPUT);
  pinMode(redLED, OUTPUT);
  
  allLEDsOff();
}

void loop() {
  // Seri porttan veri akışı kontrolü
  if (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    if (line.length() > 0) {
      line.trim();
      
      char buf[64];
      line.toCharArray(buf, sizeof(buf));
      
      int parsedCount = 0;
      char* token = strtok(buf, ",");
      while (token != NULL && parsedCount < 4) {
        features[parsedCount++] = atof(token);
        token = strtok(NULL, ",");
      }
      
      if (parsedCount == 4) {
        // Model üzerinden tahmin yürüt
        int predictedClass = model.predict(features);
        
        // Tahmine göre LED'leri güncelle
        updateLEDs(predictedClass);
        lastDataTime = millis();
        
        // PC'ye geri bildirim gönderelim
        Serial.println("[SYSTEM MONITOR]");
        Serial.print("Raw Data   : "); Serial.println(line);
        Serial.print("Metrics    : CPU="); Serial.print(features[0]); Serial.print("%, ");
        Serial.print("RAM="); Serial.print(features[1]); Serial.print("%, ");
        Serial.print("GPU="); Serial.print(features[2]); Serial.print("%, ");
        Serial.print("VRAM="); Serial.print(features[3]); Serial.println("%");
        Serial.print("Prediction: "); Serial.println(predictedClass);
        Serial.println("--------------------------------");
      }
    }
  }

  // Zaman aşımı kontrolü: Veri gelmiyorsa LED'leri söndür
  if (millis() - lastDataTime > timeoutLimit) {
    allLEDsOff();
  }
}


void updateLEDs(int predictedClass) {
  allLEDsOff();
  
  switch (predictedClass) {
    case 0:
      digitalWrite(greenLED, HIGH);
      break;
    case 1:
      digitalWrite(yellowLED, HIGH);
      break;
    case 2:
      digitalWrite(redLED, HIGH);
      break;
  }
}

void allLEDsOff() {
  digitalWrite(greenLED, LOW);
  digitalWrite(yellowLED, LOW);
  digitalWrite(redLED, LOW);
}