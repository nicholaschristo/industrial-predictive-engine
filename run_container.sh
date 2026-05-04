#!/bin/bash
docker build -t seai-predictive-maintenance .
docker run -d -p 5000:5000 -e GROQ_API_KEY="$GROQ_API_KEY" seai-predictive-maintenance
