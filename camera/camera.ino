#include <WiFi.h>
#include <WiFiUdp.h>
#include "esp_camera.h"

#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

#define IMG_PACK 1
#define chunk_pack 2
#define ACK 3
#define RESEND 4

struct frame {
  uint8_t* data;
  unsigned int size;
  unsigned int width;
  unsigned int height;
};

WiFiUDP udp;

frame* f = new frame;
const int CHUNKSIZE =  1024;
int currentFrame = 0;
bool addFrame = true;

IPAddress recvIP;
int recvPORT;
int PORT = 7777;

struct ImgPacket {
  uint8_t packetType = 1;
  unsigned int size;
  unsigned int width;
  unsigned int height;
  unsigned short numChunks;
};

struct chunkPacket {
  uint8_t packetType = 2;
  unsigned int packetID;
  uint8_t* data;
};

// Sent by the app to tell the camera that it received the full frame.
struct ackPacket {
  uint8_t packetType = 3;
  char status; // P - Received, F - Failed, R - Ready
};

const char* ssid = "RC Car";
const char* pass = "";
bool wifi_connected = false;

int sizeChunkHeader = sizeof(uint8_t) + sizeof(unsigned int);

void initCamera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer   = LEDC_TIMER_0;
  config.pin_d0       = Y2_GPIO_NUM;
  config.pin_d1       = Y3_GPIO_NUM;
  config.pin_d2       = Y4_GPIO_NUM;
  config.pin_d3       = Y5_GPIO_NUM;
  config.pin_d4       = Y6_GPIO_NUM;
  config.pin_d5       = Y7_GPIO_NUM;
  config.pin_d6       = Y8_GPIO_NUM;
  config.pin_d7       = Y9_GPIO_NUM;
  config.pin_xclk     = XCLK_GPIO_NUM;
  config.pin_pclk     = PCLK_GPIO_NUM;
  config.pin_vsync    = VSYNC_GPIO_NUM;
  config.pin_href     = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn     = PWDN_GPIO_NUM;
  config.pin_reset    = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;

  // IMPORTANT: start small
  config.frame_size   = FRAMESIZE_QVGA; // 320x240
  config.jpeg_quality = 12;             // 10–15 good range
  config.fb_count     = 1;

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed: 0x%x\n", err);
    while (true);
  }
}


void handshake() {
  char* msg;

  udp.begin(PORT);
  bool found = false;
  const char* handshake = "Hello Client. Camera Here!";
  uint8_t* handshake_buf = (uint8_t*)handshake;

  while (!found) {
    udp.beginPacket(WiFi.broadcastIP(), PORT);
    udp.write(handshake_buf, strlen(handshake));
    udp.endPacket();

    delay(5);

    udp.parsePacket();
    udp.read(msg, 1024);

    if (strcmp(msg, "Handshake Acknowledged")) {
      recvIP = udp.remoteIP();
      recvPORT = udp.remotePort();
      Serial.printf("Found Client... IP:%c   Port:%d", recvIP, recvPORT);
      found = true;
    } else {
      Serial.println("Failed to find client!");
    }
  }

}


void setup() {
  // put your setup code here, to run once:
  initCamera();

  Serial.begin(19200);

  Serial.println("Camera Initialized successfully!");
  int status = WL_IDLE_STATUS;

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();

  WiFi.begin(ssid);

  while (status != WL_CONNECTED)
  {
    Serial.println("Attempting to connect...");
    status = WiFi.status();
    Serial.printf("Debug...  status: %d\n", status);

    delay(4000);
  }

  wifi_connected = true;
  Serial.println("Connected successfully to the wifi network!");

  handshake();
}

esp_err_t camera_capture(){
    //acquire a frame
    camera_fb_t * fb = esp_camera_fb_get();
    if (!fb) {
        ESP_LOGE(TAG, "Camera Capture Failed");
        return ESP_FAIL;
    }

    f->size = fb->len;
    f->data = new uint8_t[f->size];
    memcpy(f->data, fb->buf, f->size);
    f->width = fb->width;
    f->height = fb->height;
  
    //return the frame buffer back to the driver for reuse
    esp_camera_fb_return(fb);
    return ESP_OK;
}

char sendFrameData() {
  int numChunks = (f->size / CHUNKSIZE) + 1;
  ImgPacket* imgP = new ImgPacket;
  uint8_t* buf;
  uint8_t* recv_buf;
  int pos = 0;

  imgP->size = f->size;
  imgP->width = f->width;
  imgP->height = f->height;
  imgP->numChunks = numChunks;
  buf = (uint8_t*)imgP;

  udp.beginPacket(recvIP, recvPORT);
  udp.write(buf, sizeof(ImgPacket));
  udp.endPacket();

  delete imgP;

  // Listen for ack packet
  unsigned long timer = millis();
  while (millis() - timer < 200 )
  {
    int size = udp.parsePacket();
    if (size > 0) {
      udp.read(recv_buf, sizeof(ackPacket));
      if (recv_buf[0] == ACK && (char)recv_buf[1] == 'R') {
        break;
      }
    }
  }

  Serial.println("Sending chunks.");
  chunkPacket* chunk_p = new chunkPacket;
  chunk_p->data = new uint8_t[CHUNKSIZE];
  for (int i = 0; i < numChunks; i++) {
    chunk_p->packetID = i;
    memcpy(chunk_p->data, f->data+pos, CHUNKSIZE);
    Serial.printf("Sending packet %d", i);
    buf = (uint8_t*)chunk_p;
    pos += CHUNKSIZE;

    udp.beginPacket(recvIP, recvPORT);
    udp.write(buf, sizeChunkHeader);
    udp.write(chunk_p->data, CHUNKSIZE);
    udp.endPacket();

    delay(1);
  }

  pos = 0;

  // Check for any resend requests
  timer = millis();
  while (millis() - timer < 1500) {
    int size = udp.parsePacket();
    if (size > 0) {
      udp.read(recv_buf, sizeChunkHeader);
      
      if (recv_buf[0] == RESEND) {
        unsigned int packetNum = *((unsigned int*)(recv_buf+1));
        chunk_p->packetID = packetNum;
        memcpy(chunk_p->data, f->data+(CHUNKSIZE * packetNum), CHUNKSIZE);
        Serial.printf("Resending packet %d", packetNum);
        buf = (uint8_t*)chunk_p;

        udp.beginPacket(recvIP, recvPORT);
        udp.write(buf, sizeChunkHeader);
        udp.write(chunk_p->data, CHUNKSIZE);
        udp.endPacket();
      }
    }
  }

  delete[] chunk_p->data;
  delete chunk_p;
  delete[] f->data;

}

void loop() {
  // put your main code here, to run repeatedly:
  esp_err_t status = camera_capture();

  delay(10);

}
