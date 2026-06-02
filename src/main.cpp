#include <Arduino.h>
#include <SoftwareSerial.h>
#include <WiFiEsp.h>
#include <string.h>

// Pinos do Sensor Ultrassônico HC-SR04
const int trigPin = 9;
const int echoPin = 10;

// Pino do Buzzer
const int buzzerPin = 8;

// ESP-01S via SoftwareSerial
SoftwareSerial espSerial(2, 3); // RX, TX
WiFiEspClient client;

// Wi-Fi e servidor
const char* ssid = "Moto_edge_40_Neo";
const char* pass = "123456789";
const char* serverIp = "10.127.219.160";
const int serverPort = 8000;

// ==========================================
// PARÂMETROS DO SISTEMA (Ajuste conforme necessário)
// ==========================================
float distancia_base = 0.0;
const int MARGEM_TOLERANCIA_CM = 15;

// Configuração da Média Móvel
const int NUM_LEITURAS = 10;
float leituras[NUM_LEITURAS];
int index_leitura = 0;
float total_leituras = 0;
float media_atual = 0;

// Temporização (Non-blocking delay)
unsigned long ultimo_tempo_medicao = 0;
const long INTERVALO_MEDICAO_MS = 250; // 250 milissegundos para detecção rápida (Média de 10 leituras = 2.5s)

unsigned long ultimo_tempo_envio = 0;
const long INTERVALO_ENVIO_MS = 5000; // 5 segundos para não sobrecarregar Wi-Fi/Servidor

// Controle de reconexão Wi-Fi para não travar o sensor
unsigned long ultimo_tentativa_wifi = 0;
const long INTERVALO_RECONEXAO_WIFI = 60000; // Tenta reconectar apenas a cada 60s

void calibrar();
float lerDistancia();
void atualizarMediaMovel(float nova_leitura);
void verificarPostura();
void tentarReconectarWiFi();
void enviarDadosPostura();

void setup() {
  Serial.begin(9600);
  
  // Tenta garantir que o ESP esteja em 9600 baud, caso tenha vindo com 115200 de fabrica
  espSerial.begin(115200);
  espSerial.println(F("AT+UART_DEF=9600,8,1,0,0"));
  delay(500);
  espSerial.begin(9600);
  
  WiFi.init(&espSerial);

  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(buzzerPin, OUTPUT);

  for (int i = 0; i < NUM_LEITURAS; i++) {
    leituras[i] = 0;
  }

  Serial.println(F("Conectando ao Wi-Fi..."));
  int status = WL_IDLE_STATUS;
  int tentativas = 0;
  
  while (status != WL_CONNECTED && tentativas < 5) {
    status = WiFi.begin(ssid, pass);
    if (status != WL_CONNECTED) {
      Serial.println(F("Falha. Tentando de novo em 3s..."));
      delay(3000);
      tentativas++;
      status = WL_IDLE_STATUS; // Força re-verificação
    }
  }

  if (status == WL_CONNECTED) {
    Serial.println(F("\nWi-Fi conectado!"));
    Serial.print(F("IP: "));
    Serial.println(WiFi.localIP());
  } else {
    Serial.println(F("\nERRO: Nao foi possivel conectar ao Wi-Fi."));
    Serial.println(F("Verifique SSID/Senha, rede 2.4GHz ou energia do ESP-01."));
  }

  calibrar();
}

void loop() {
  unsigned long tempo_atual = millis();

  // 1. Leitura rápida do sensor e verificação de postura
  if (tempo_atual - ultimo_tempo_medicao >= INTERVALO_MEDICAO_MS) {
    ultimo_tempo_medicao = tempo_atual;

    float distancia = lerDistancia();

    if (distancia > 2.0 && distancia < 200.0) {
      atualizarMediaMovel(distancia);
      verificarPostura();
    }
  }

  // 2. Envio espaçado dos dados via Wi-Fi para evitar travamentos
  if (tempo_atual - ultimo_tempo_envio >= INTERVALO_ENVIO_MS) {
    ultimo_tempo_envio = tempo_atual;
    if (media_atual > 0) { // Só envia se já tivermos alguma média calculada
      enviarDadosPostura();
    }
  }
}

void calibrar() {
  Serial.println(F("==============================="));
  Serial.println(F(" INICIANDO CALIBRACAO..."));
  Serial.println(F(" Sente-se com a postura correta"));
  Serial.println(F("==============================="));

  for (int i = 0; i < 3; i++) {
    tone(buzzerPin, 1000);
    delay(200);
    noTone(buzzerPin);
    delay(200);
  }

  delay(3000);

  float soma = 0;
  int leituras_validas = 0;

  Serial.println(F("Lendo posicao base..."));
  for (int i = 0; i < 10; i++) {
    float d = lerDistancia();
    if (d > 2.0 && d < 200.0) {
      soma += d;
      leituras_validas++;
    }
    delay(500);
  }

  if (leituras_validas > 0) {
    distancia_base = soma / leituras_validas;
    Serial.print(F("CALIBRACAO CONCLUIDA! Distancia ideal lida: "));
    Serial.print(distancia_base);
    Serial.println(F(" cm"));

    for (int i = 0; i < NUM_LEITURAS; i++) {
      atualizarMediaMovel(distancia_base);
    }

    tone(buzzerPin, 1500);
    delay(1000);
    noTone(buzzerPin);
  } else {
    Serial.println(F("ERRO NA CALIBRACAO. Nada detectado. Reinicie o Arduino."));
    while (1);
  }
}

float lerDistancia() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duracao = pulseIn(echoPin, HIGH, 30000);
  if (duracao == 0) return 0;

  return (duracao * 0.0343) / 2.0;
}

void atualizarMediaMovel(float nova_leitura) {
  total_leituras = total_leituras - leituras[index_leitura];
  leituras[index_leitura] = nova_leitura;
  total_leituras = total_leituras + leituras[index_leitura];
  index_leitura++;

  if (index_leitura >= NUM_LEITURAS) {
    index_leitura = 0;
  }

  media_atual = total_leituras / NUM_LEITURAS;

  Serial.print(F("Leitura instantanea: "));
  Serial.print(nova_leitura);
  Serial.print(F(" cm  |  Media movel: "));
  Serial.println(media_atual);
}

void verificarPostura() {
  if (media_atual < (distancia_base - MARGEM_TOLERANCIA_CM)) {
    Serial.println(F("!!! ALERTA: POSTURA DEGRADADA !!!"));
    tone(buzzerPin, 300);
  } else {
    noTone(buzzerPin);
  }
}

void tentarReconectarWiFi() {
  unsigned long tempo_atual = millis();
  
  // Tenta reconectar apenas se já se passou o intervalo de reconexão
  if (tempo_atual - ultimo_tentativa_wifi >= INTERVALO_RECONEXAO_WIFI) {
    ultimo_tentativa_wifi = tempo_atual;
    
    Serial.println(F("\n[Offline] Tentando reconectar ao Wi-Fi..."));
    
    // Desliga o buzzer antes para não ficar apitando preso durante o block do WiFi
    noTone(buzzerPin);
    
    WiFi.begin(ssid, pass);
    
    if (WiFi.status() == WL_CONNECTED) {
      Serial.println(F("Reconectado com sucesso!"));
    } else {
      Serial.println(F("Falha na reconexao. Operando de forma standalone..."));
    }
  }
}

void enviarDadosPostura() {
  if (WiFi.status() != WL_CONNECTED) {
    tentarReconectarWiFi();
    return; // Não tenta enviar se não estiver conectado
  }

  char jsonPayload[64];
  char valStr[10];
  dtostrf(media_atual, 4, 2, valStr);
  snprintf(jsonPayload, sizeof(jsonPayload), "{\"value\": %s}", valStr);

  if (client.connect(serverIp, serverPort)) {
    char httpRequest[256];
    snprintf(httpRequest, sizeof(httpRequest), 
      "POST /api/v1/sensors/1/reading/ HTTP/1.0\r\n"
      "Host: %s:%d\r\n"
      "Content-Type: application/json\r\n"
      "Content-Length: %d\r\n"
      "\r\n"
      "%s", 
      serverIp, serverPort, strlen(jsonPayload), jsonPayload
    );
    
    client.print(httpRequest);

    Serial.print(F("Dados enviados: "));
    Serial.println(jsonPayload);

    // Esvaziar o buffer (Ler a resposta HTTP) para não corromper a comunicação AT com o ESP-01
    unsigned long tempoEspera = millis();
    while (client.connected() && millis() - tempoEspera < 2000) {
      while (client.available()) {
        client.read(); // Joga fora os bytes da resposta (ex: 201 Created)
      }
    }

    client.stop();
  } else {
    Serial.println(F("Falha ao conectar ao servidor."));
  }
}