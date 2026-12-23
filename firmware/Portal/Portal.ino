#include <M5Unified.h>
#include <Adafruit_NeoPixel.h>
#include <Preferences.h>

Adafruit_NeoPixel chamber(3, 9, NEO_GRB + NEO_KHZ800);
Preferences settings;
const char *destinations[] = {"C-137", "C-500", "E-616", "F-042"};
const uint8_t masks[] = {63,6,91,79,102,109,125,7,127,111};
int destination = 0, volume = 2, brightness = 3;
int16_t wave[12000];
uint32_t lastInput, start;
bool active = false, saving = false;

void refresh() {
  M5.Display.setBrightness(brightness * 50);
  M5.Display.fillScreen(TFT_BLACK);
  for (int i = 0; i < 5; i++) {
    char c = destinations[destination][i];
    int mask = c == 'C' ? 57 : c == 'E' ? 121 : c == 'F' ? 113 : c == '-' ? 64 : masks[c-'0'];
    const int bars[][4] = {{5,0,28,6},{32,5,6,36},{32,47,6,36},{5,82,28,6},
                           {0,47,6,36},{0,5,6,36},{5,41,28,6}};
    for (int j = 0; j < 7; j++) {
      auto b = bars[j];
      M5.Display.fillRoundRect(9 + 46*i + b[0], 14+b[1], b[2], b[3], 2,
                               mask & (1<<j) ? TFT_RED : 0x2000);
    }
  }
  M5.Display.setCursor(64,115);
  M5.Display.setTextColor(TFT_RED);
  M5.Display.printf("VOL %d   LIGHT %d", volume, brightness);
  M5.Speaker.setVolume(volume * 38);
}

void setup() {
  auto cfg = M5.config();
  cfg.internal_mic = false;
  cfg.output_power = true;
  M5.begin(cfg);
  M5.Display.setRotation(1);
  M5.Speaker.begin();
  chamber.begin();
  settings.begin("portal");
  destination = constrain(settings.getInt("dest", destination), 0, 3);
  volume = constrain(settings.getInt("volume", volume), 0, 4);
  brightness = constrain(settings.getInt("light", brightness), 1, 4);
  float phase = 0;
  for (int i=0; i<12000; i++) {
    float t = i/16000.f;
    phase += TWO_PI * (160 + 930*expf(-5*t) + 72*sinf(46*t)) / 16000;
    wave[i] = 12500 * sinf(PI*t/.75f) * (sinf(phase)+.35f*sinf(2.03f*phase));
  }
  refresh();
  lastInput = millis();
}

void loop() {
  M5.update();
  uint32_t now = millis();
  auto &key = M5.BtnA;
  if (key.wasHold() || key.wasDecideClickCount() || M5.BtnB.wasClicked()) {
    lastInput = now;
    if (saving) saving = false; // The first press only wakes the prop.
    else if (key.wasHold()) settings.putInt("volume", volume = (volume+1)%5);
    else if (key.wasDoubleClicked()) settings.putInt("dest", destination = (destination+1)%4);
    else if (key.wasSingleClicked()) {
      start = now;
      active = true;
      if (volume) M5.Speaker.playRaw(wave,12000,16000,false,1,0,true);
    } else settings.putInt("light", brightness = brightness%4 + 1);
    refresh();
  }
  if (now-lastInput >= 60000) {
    if (!saving) {
      M5.Display.setBrightness(0);
      chamber.clear();
      chamber.show();
      saving = true;
    }
    delay(35);
    return;
  }
  if (now-start >= 1100) active = false;
  int level = brightness * (active ? 25 + 9*sinf((now-start)*.018f) : 6 + 3*sinf(now*.0025f));
  chamber.fill(chamber.Color(level/5,level,level/16));
  chamber.show();
  delay(16);
}
