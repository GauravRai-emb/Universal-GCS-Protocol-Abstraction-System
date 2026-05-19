# Universal GCS Protocol Abstraction System

A Unified Ground Control Station (GCS) Prototype for protocol-agnostic autonomous system communication, developed for the iDEX Defence Innovation Challenge.

## Overview

This project demonstrates a protocol abstraction architecture capable of identifying, validating, and processing heterogeneous autonomous system communication protocols inside a unified Ground Control Station framework.

The current prototype integrates:

- MAVLink telemetry streams from ArduPilot SITL
- LoRaWAN uplink communication through The Things Stack (TTS)
- Real-time protocol classification
- Protocol authenticity verification
- Unified telemetry visualization layer

The system establishes a foundational architecture for interoperable command-and-control systems capable of operating across UAVs, UGVs, IoT sensor grids, and distributed autonomous defence assets.

# Key Features

## MAVLink Detection Engine
- Real MAVLink packet parsing using pymavlink
- Header-level detection using MAVLink STX bytes (0xFD / 0xFE)
- Live telemetry extraction
- Position and attitude monitoring
- SITL-integrated UAV simulation

## LoRaWAN Detection Engine
- LoRaWAN uplink authenticity verification
- FCnt progression monitoring
- Device identity validation
- MQTT-based uplink ingestion
- TTS-compatible architecture

## Protocol Abstraction Layer
- Unified protocol normalization pipeline
- Protocol-independent telemetry handling
- Dynamic protocol classification
- Common telemetry representation framework

## Unified GCS Interface
- Real-time protocol status monitoring
- Simultaneous MAVLink and LoRaWAN detection
- Live telemetry visualization
- Protocol authenticity indicators


# System Architecture

```text
                +----------------------+
                |   Autonomous Assets  |
                +----------+-----------+
                           |
          ---------------------------------------
          |                                     |
          v                                     v

+--------------------+          +----------------------------+
| MAVLink UAV System |          | LoRaWAN Sensor Network     |
| (ArduPilot SITL)   |          | (TTS + MQTT Integration)   |
+----------+---------+          +-------------+--------------+
           |                                      |
           v                                      v

+-------------------------------------------------------------+
|              PROTOCOL ABSTRACTION LAYER                     |
|-------------------------------------------------------------|
| Header Validation | Identity Verification | Parsing Engine |
| Protocol Mapping  | Telemetry Normalizer  | Auth Engine    |
+-------------------------------------------------------------+
                           |
                           v

+-------------------------------------------------------------+
|                 UNIVERSAL GCS INTERFACE                     |
|-------------------------------------------------------------|
| Real-Time Monitoring | Telemetry Fusion | Status Detection |
+-------------------------------------------------------------+