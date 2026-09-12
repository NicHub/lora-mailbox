# Scratchpad LoRa Mailbox

https://wiki.seeedstudio.com/XIAO_BLE/

Hi,

In your schematic, P0.17_CHG drives the RED_CHG LED but is also tied to the PRETERM pin of the BQ25100.
According to the datasheet, PRETERM should only be connected to a resistor to GND to set pre-charge and termination currents.

Could you clarify why P0.17_CHG is connected in both places?

Thanks!

Set P0.14 to output Sink only to enable BAT voltage read

## Pinout

| schematics¹    | variant.h                 | pin mode | state                                          |
| -------------- | ------------------------- | -------- | ---------------------------------------------- |
| P0.13_HICHG    | PIN_CHARGING_CURRENT (22) | OUTPUT   | LOW: High charging current (100 mA)            |
|                |                           |          | HIGH: Low charging current (50 mA)             |
|                |                           |          |                                                |
| P0.14_READ_BAT | VBAT_ENABLE (14)          | OUTPUT   | Must be set to HIGH when charging              |
|                |                           | INPUT    | Pin mode INPUT ensure lowest current           |
|                |                           |          | consumption when battery reading is not needed |
|                |                           |          |                                                |
| P0.17_CHG      | ?                         | INPUT    | LOW: charging in progress                      |
|                |                           |          | HIGH: not charging or fully charged            |
|                |                           |          |                                                |
| P0.31_AIN7_BAT | PIN_VBAT (32)             | INPUT    | Analog read                                    |

¹ https://files.seeedstudio.com/wiki/XIAO-BLE/Seeed-Studio-XIAO-nRF52840-Sense-v1.1.pdf

BQ25100 https://www.ti.com/lit/ds/symlink/bq25100a.pdf

---

## MQTT character count limit

-   [knolleary/PubSubClient] character count per message is limited to 233.
-   [PsychicMqttClient] character count per message is limited by hardware.

[knolleary/PubSubClient]: https://registry.platformio.org/libraries/knolleary/PubSubClient
[PsychicMqttClient]: https://github.com/theelims/PsychicMqttClient.git

```cpp
    // Check the maximum number of character that can be sent with knolleary/PubSubClient on ESP32S3
    // The answer is 233.
    Serial.println("Starting string length test to test.mosquitto.org...");
    WiFiClient mqttTestClient;
    PubSubClient mqttTest(mqttTestClient);
    mqttTest.setServer("test.mosquitto.org", 1883);

    // Connect to the test broker
    if (mqttTest.connect("ESP32LoRaMailboxClient")) {
        // Loop from 0 to 999
        for (int i = 0; i < 1000; i++) {
            char message[i];
            String fmt = "%0" + String(i) + "d";
            sprintf(message, fmt.c_str(), i);

            // Publish the string to the stringlengthtest topic
            mqttTest.publish("stringlengthtest", message);

            Serial.printf("Published to test.mosquitto.org: %s\n", message);
            delay(100); // Small delay to avoid overwhelming the broker
        }
        mqttTest.disconnect();
        Serial.println("String length test completed.");
    } else {
        Serial.println("Failed to connect to test.mosquitto.org");
    }
```

With ZSH and mosquitto_pub the limit is 10E6 characters

zsh: argument list too long: mosquitto_pub

```zsh
mosquitto_sub -h test.mosquitto.org -t "stringlengthtest"
```

```zsh
for ((i=1E6; i <= 10E6; i+=1E6)); do
    message=$(printf "%0${i}d" $i)
    echo "i=$i: $message"
    mosquitto_pub -h test.mosquitto.org -t stringlengthtest -m "$message"
done
```

```bash
mosquitto_sub -h test.mosquitto.org -t "mailboxtest"

pio device monitor -e seeed_xiao_esp32s3-rx
pio device monitor -e seeed_xiao_esp32s3-rx | jq -RrS '. as $line | try ($line | fromjson) catch $line'
pio device monitor -e seeed_xiao_esp32s3-rx | jq -R --unbuffered -S 'fromjson? // empty'
pio device monitor -e seeed_xiao_esp32s3-rx | jq -RS 'fromjson? // empty'
```

# IoT BMS Requirements

Goal: choose a safe and reliable battery solution for small IoT devices, with long battery life and easy integration.

**Must-have features**

-   Overcharge protection
-   Deep discharge protection
-   Short circuit protection
-   Reverse polarity protection
-   Minimal self-consumption
-   Cost compatible with Arduino
-   Easily available

**Nice-to-have features**

-   Outdoor use compliant
-   Solar charging support
-   USB charging support
-   Ability to power the device while charging


## Vérifier platformio.ini

```bash
pio project config
```

# IDs

rolf
18140340520724564038
FBBF6F978A698846
nico
5122412905211900040
47167765C8083088

# TODO

...

# LoRa settings

```cpp
#define LORA_SETTINGS 1

#if LORA_SETTINGS == 0
// Default parameters defined in SX1262.h.
#define LORA_FREQ 434.0 // Seeed XIA SX1262 range is 862 - 930 MHz
#define LORA_BW 125.0
#define LORA_SF 9
#define LORA_CR 7
#define LORA_SYNCWORD RADIOLIB_SX126X_SYNC_WORD_PRIVATE
#define LORA_POWER 10
#define LORA_PREAMBLELENGTH 8
#define LORA_TCXOVOLTAGE 1.6
#define LORA_USEREGULATORLDO false

#elif LORA_SETTINGS == 1
#define LORA_FREQ 868.0
#define LORA_BW 62.5
#define LORA_SF 12
#define LORA_CR 8
#define LORA_SYNCWORD RADIOLIB_SX126X_SYNC_WORD_PRIVATE
#define LORA_POWER 14
#define LORA_PREAMBLELENGTH 12
#define LORA_TCXOVOLTAGE 1.6
#define LORA_USEREGULATORLDO false
#endif
```


```bash
mosquitto_pub \
    -h mqtt.ouilogique.ch \
    -p 8883 \
    --insecure \
    -u guest \
    -P guest123 \
    -t "mbx_nj/simulator/pwm" \
    -m "$(
        printf \
            '{"host":"%s","timestamp":"%s"}' \
            "$(hostname)" \
            "$(date '+%Y-%m-%dT%H:%M:%S')"
    )"
```

```bash
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_nj/#" | jq -S .
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_nj/#" -v
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_nj/+/heartbeat_rx" -v
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_nj/98:3D:AE:ED:0E:E4/heartbeat_rx" -v

mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_rz/#" | jq -S .
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_rz/#" -v
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_rz/+/heartbeat_rx" -v
mosquitto_sub -h mqtt.ouilogique.ch -p 8883 -u guest -P guest123 -t "mbx_rz/B8:F8:62:F8:B0:E8/heartbeat_rx" -v

```

-   ESP32 Deep Sleep Current: What the Datasheet Says vs What You'll Actually Measure
    -   https://hubble.com/community/guides/esp32-deep-sleep-current-what-the-datasheet-says-vs-what-you-ll-actually-measure/#three-fixes-that-dont-require-a-custom-pcb

-   TTN (The Things Network) Platform Connection & Usage
    -   https://docs.m5stack.com/en/guide/lora/lorawan/ttn

-   ESP32 Guide 2026
    -   https://www.youtube.com/watch?v=CfIjInYch7U
    -   https://dronebotworkshop.com/esp32-2026/
    -   https://dronebotworkshop.com/esp32-2026/#ESP32_Variant_Comparison
    -   https://dronebotworkshop.com/esp32-2026/#General_Purpose_Experimenter_Boards

## Niveaux acceptables

  | Niveau     |            RSSI |                            SNR | Interprétation                                                    |
  | ---------- | --------------: | -----------------------------: | ----------------------------------------------------------------- |
  | Excellent  |       > -90 dBm |                        > +7 dB | Liaison très confortable, forte marge                             |
  | Bon        |  -90 à -105 dBm |                      0 à +7 dB | Fonctionnement normal, stable                                     |
  | Acceptable | -105 à -120 dBm |                      -7 à 0 dB | Encore exploitable, marge réduite                                 |
  | Limite     | -120 à -127 dBm |                    -15 à -7 dB | Risque réel de pertes, messages partiellement corrompus possibles |
  | Critique   |      < -127 dBm |                       < -15 dB | Réception au bord de la rupture, décodage très instable           |
  | Perdu      |        variable | trop bas pour le réglage radio | plus de message décodable                                         |

## JSONL

```json
{
  "LORA": {
    "LORA_BW": 62.5,
    "LORA_CR": 8,
    "LORA_FREQ": 868,
    "LORA_POWER": 14,
    "LORA_PREAMBLE_LENGTH": 12,
    "LORA_PROFILE_COUNT": 3,
    "LORA_PROFILE_INDEX": 0,
    "LORA_PROFILE_NAME": "lora_profile_faraday_cage",
    "LORA_SF": 12,
    "LORA_SYNCWORD": 18,
    "LORA_TCXO_VOLTAGE": 1.6,
    "LORA_USE_REGULATOR_LDO": false
  },
  "RX": {
    "RX_BOARD_ID": "98:3D:AE:ED:0E:E4",
    "RX_BUILD_LOCAL_TIME": "2026-04-26T18:38:05+02:00",
    "RX_COUNTER": 105,
    "RX_CURRENT_LOCAL_TIME": "2026-04-30T14:17:38+02:00",
    "RX_DEBUG": true,
    "RX_GIT_HEAD_COMMIT_ID": "f5fffc1",
    "RX_GIT_UNCOMMITTED_FILES_COUNT": "0",
    "RX_TRIGGER": "LORA_PAYLOAD_RECEIVED",
    "RX_WEB_UI_URL": "http://172.20.10.3",
    "RX_WIFI_NETWORKS": [
      {
        "bssid": "5A:23:56:CF:6A:46",
        "configured": true,
        "connected": true,
        "rssi_dbm": -53,
        "ssid": "nicophone2",
        "visible": true
      }
    ],
    "RX_WIFI_NETWORKS_REPORT_VERBOSITY": 1,
    "RX_WS_CLIENT_COUNT": 0
  },
  "RX_TX": {
    "RX_TX_COUNTER_ERROR_COUNT": 0,
    "RX_TX_COUNTER_STATUS": "OK",
    "RX_TX_RSSI_DBM": -76,
    "RX_TX_SNR_DB": 5.25
  },
  "TX": {
    "TX_BOARD_ID": "47167765C8083088",
    "TX_COUNTER": 105,
    "TX_DEBUG": true,
    "TX_GIT_HEAD_COMMIT_ID": "f5fffc1",
    "TX_GIT_UNCOMMITTED_FILES_COUNT": "0",
    "TX_JSON_STRING": "{\"TX_BOARD_ID\":\"47167765C8083088\",\"TX_COUNTER\":105,\"TX_DEBUG\":true,\"TX_GIT_HEAD_COMMIT_ID\":\"f5fffc1\",\"TX_GIT_UNCOMMITTED_FILES_COUNT\":\"0\",\"TX_TRIGGER\":\"WAKEUP_PIN_HIGH\",\"TX_VBAT_RAW\":85,\"TX_VBAT_DROP_PER_MSG_RAW\":-0.038095}",
    "TX_TRIGGER": "WAKEUP_PIN_HIGH",
    "TX_VBAT_DROP_PER_MSG_RAW": -0.038095,
    "TX_VBAT_GLYPH": "🔌",
    "TX_VBAT_MV": 863,
    "TX_VBAT_PERCENT": 0,
    "TX_VBAT_RAW": 85,
    "TX_VBAT_STATUS": "NOBAT"
  }
}
```

```json
{
  "RX": {
    "RX_BOARD_ID": "98:3D:AE:ED:0E:E4",
    "RX_BUILD_LOCAL_TIME": "2026-04-26T18:38:05+02:00",
    "RX_CURRENT_LOCAL_TIME": "2026-04-30T14:17:40+02:00",
    "RX_GIT_HEAD_COMMIT_ID": "f5fffc1",
    "RX_GIT_UNCOMMITTED_FILES_COUNT": "0",
    "RX_TRIGGER": "HEARTBEAT_RX",
    "RX_WEB_UI_URL": "http://172.20.10.3",
    "RX_WIFI_NETWORKS": [
      {
        "bssid": "5A:23:56:CF:6A:46",
        "configured": true,
        "connected": true,
        "rssi_dbm": -56,
        "ssid": "nicophone2",
        "visible": true
      }
    ],
    "RX_WIFI_NETWORKS_REPORT_VERBOSITY": 1
  }
}
```

## FreeRTOS

```bash
git switch --detach fa6d5c2

git worktree add -d ../lora-mailbox-before-rtos fa6d5c2
```

Le commit juste avant la première introduction de `#include <FreeRTOS.h>` dans src/TX_nRF52/TX_nRF52.cpp est :

  - fa6d5c2 - refactor: Architectural improvements for ODR, memory and performance

  La première apparition de cette ligne est dans :

  - 29eb153 - refactor: simplify TX heartbeat sleep logic using FreeRTOS semaphores

Pour le retrouver

```bash
git log --reverse -S'#include <FreeRTOS.h>' --follow -- src/TX_nRF52/TX_nRF52.cpp
```

```bash
# On macOS, the `date` command does not support GNU format specifiers.
# So install `coreutils` and use `gdate`
brew install coreutils
```

```bash
# Priority: Min, Low, Default, High, Max
NTFY_USERNAME=...
NTFY_PASSWORD=...
command -v gdate >/dev/null 2>&1 || alias gdate=date
curl -fsS \
    -u "$NTFY_USERNAME:$NTFY_PASSWORD" \
    -H "Title: 🤔 $(TZ=Europe/Zurich gdate '+%Y-%m-%dT%H:%M:%S%:z')" \
    -H 'Priority: Max' \
    -d "$(
        printf \
            '{"type":"%s","host":"%s","timestamp":"%s"}' \
            "Test" \
            "$(hostname)" \
            "$(TZ=Europe/Zurich gdate '+%Y-%m-%dT%H:%M:%S%:z')"
    )" \
    https://ntfy.ouilogique.ch/mbx_nj
```

-   2026-06-04
    -   Recharge batterie 18650
    -   Dernier heartbeat
        -   05:51:55
        -   3575 mV / 336
        -   cnt 6675
    -   Recharge (chargeur vape XTAR VC4)
        -   1862 mAh / 4.2 V
