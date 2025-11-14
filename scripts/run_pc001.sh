#!/bin/bash
# Convenience script to run PC-001 producer-consumer demonstration

python -m src.pc001.main \
    --items 50 \
    --queue-capacity 8 \
    --producers 1 \
    --consumers 2 \
    --prod-delay-ms 5 \
    --cons-delay-ms 10 \
    --impl condition

