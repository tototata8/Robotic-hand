#include <Servo.h>

Servo thumb, index, middle, ring, pinky;

// ==========================================
// CALIBRATION SETTINGS - Adjust these!
// ==========================================

// If fingers are mapped wrong, swap the pin numbers here
// Current order: Thumb, Index, Middle, Ring, Pinky
int pins[] = {10, 6, 9, 5, 3};

// If a finger bends when it should open (or vice versa), flip its min/max
// Format: {OPEN angle, CLOSED angle}
int thumbAngles[]  = {150, 10};  
int indexAngles[]  = {150, 10};
int middleAngles[] = {150, 10};
int ringAngles[]   = {150, 10};
int pinkyAngles[]  = {150, 10};

// ==========================================

const byte numChars = 32;
char receivedChars[numChars];
boolean newData = false;

void setup() {
  Serial.begin(115200);

  thumb.attach(pins[0]);
  index.attach(pins[1]);
  middle.attach(pins[2]);
  ring.attach(pins[3]);
  pinky.attach(pins[4]);

  // Open all fingers on startup
  thumb.write(thumbAngles[0]);
  index.write(indexAngles[0]);
  middle.write(middleAngles[0]);
  ring.write(ringAngles[0]);
  pinky.write(pinkyAngles[0]);

  delay(1000);
  Serial.println("READY");
}

void loop() {
  recvWithStartEndMarkers();
  if (newData == true) {
    parseData();
    newData = false;
  }
}

void recvWithStartEndMarkers() {
  static boolean recvInProgress = false;
  static byte ndx = 0;
  char startMarker = '<';
  char endMarker = '>';
  char rc;

  while (Serial.available() > 0 && newData == false) {
    rc = Serial.read();
    if (recvInProgress == true) {
      if (rc != endMarker) {
        receivedChars[ndx] = rc;
        ndx++;
        if (ndx >= numChars) { ndx = numChars - 1; }
      } else {
        receivedChars[ndx] = '\0';
        recvInProgress = false;
        ndx = 0;
        newData = true;
      }
    } else if (rc == startMarker) {
      recvInProgress = true;
    }
  }
}

int mapAngle(int pythonAngle, int openAngle, int closedAngle) {
  // Python sends 10=open, 150=closed
  // This maps it to YOUR servo's actual open/closed angles
  return map(pythonAngle, 10, 150, openAngle, closedAngle);
}

void parseData() {
  char * strtokIndx;
  int rawAngles[5];

  strtokIndx = strtok(receivedChars, ",");
  rawAngles[0] = atoi(strtokIndx);

  for (int i = 1; i < 5; i++) {
    strtokIndx = strtok(NULL, ",");
    rawAngles[i] = atoi(strtokIndx);
  }

  delay(10);
  thumb.write(mapAngle(rawAngles[0], thumbAngles[0], thumbAngles[1]));
  index.write(mapAngle(rawAngles[1], indexAngles[0], indexAngles[1]));
  middle.write(mapAngle(rawAngles[2], middleAngles[0], middleAngles[1]));
  ring.write(mapAngle(rawAngles[3], ringAngles[0], ringAngles[1]));
  pinky.write(mapAngle(rawAngles[4], pinkyAngles[0], pinkyAngles[1]));
}

