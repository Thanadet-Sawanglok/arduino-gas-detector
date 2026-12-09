
// Gas Flow Monitoring and Automatic Valve Closing

const int gasPin = A0;

// L298 Motor Driver
const int IN1 = 5;
const int IN2 = 4;

// Alarm LED
const int alarmLED = 13;

// Gas limit
const int gasLimit = 70;

// Motor closing time
const unsigned long closeTime = 1500;

bool valveClosed = false;
bool motorRunning = false;

unsigned long motorStartTime = 0;

void setup() {

  Serial.begin(9600);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(alarmLED, OUTPUT);

  stopMotor();

  digitalWrite(alarmLED, LOW);

  Serial.println("Gas Monitoring System Ready");
}

void loop() {

  // Read gas flow
  int sensorValue = analogRead(gasPin);

  int gasFlow = map(sensorValue, 0, 1023, 0, 100);

  Serial.print("Gas Flow: ");
  Serial.print(gasFlow);
  Serial.println("%");

  // Alarm control
  if (gasFlow > gasLimit) {
    digitalWrite(alarmLED, HIGH);
  }
  else {
    digitalWrite(alarmLED, LOW);
  }

  // Gas exceeds limit: close valve
  if (gasFlow > gasLimit && !valveClosed && !motorRunning) {

    Serial.println("WARNING! GAS FLOW TOO HIGH!");

    closeValve();
  }

  // Check motor closing time
  if (motorRunning) {

    if (millis() - motorStartTime >= closeTime) {

      stopMotor();

      motorRunning = false;
      valveClosed = true;

      Serial.println("VALVE_CLOSED");
    }
  }

  delay(100);
}

// Close valve
void closeValve() {

  Serial.println("CLOSING_VALVE");

  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  motorStartTime = millis();
  motorRunning = true;
}

// Stop motor
void stopMotor() {

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
}
