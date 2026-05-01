#!/bin/bash

echo "🧪 Testing Financial Crime GraphRAG API..."
echo ""

BASE_URL="http://localhost:8000"

# Test 1: Health check
echo "1️⃣  Testing health endpoint..."
curl -s $BASE_URL/health | python3 -m json.tool
echo ""

# Test 2: Graph stats
echo "2️⃣  Testing graph stats..."
curl -s $BASE_URL/graph/stats | python3 -m json.tool
echo ""

# Test 3: Get entity
echo "3️⃣  Testing get entity (Apex Holdings)..."
curl -s $BASE_URL/graph/entity/company_apex_holdings | python3 -m json.tool
echo ""

# Test 4: Ownership chain
echo "4️⃣  Testing ownership chain..."
curl -s "$BASE_URL/graph/ownership-chain/company_apex_holdings?max_depth=3" | python3 -m json.tool
echo ""

# Test 5: Investigation
echo "5️⃣  Testing investigation..."
curl -s -X POST $BASE_URL/investigate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Are any directors of Apex Holdings connected to sanctioned entities?",
    "max_depth": 4
  }' | python3 -m json.tool
echo ""

echo "✅ API tests completed!"
