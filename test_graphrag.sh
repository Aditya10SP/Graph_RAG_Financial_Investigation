#!/bin/bash

# Test script for GraphRAG endpoints

API_BASE="http://localhost:8000"

echo "========================================="
echo "GraphRAG API Test Script"
echo "========================================="
echo ""

# 1. Check status
echo "1. Checking GraphRAG status..."
curl -s "${API_BASE}/graphrag/status" | python3 -m json.tool
echo ""
echo ""

# 2. Start indexing
echo "2. Starting GraphRAG indexing..."
curl -s -X POST "${API_BASE}/graphrag/index" \
  -H "Content-Type: application/json" \
  -d '{"max_community_levels": 3}' | python3 -m json.tool
echo ""
echo ""

echo "Waiting for indexing to complete (this may take a few minutes)..."
echo "Check status with: curl ${API_BASE}/graphrag/status"
echo ""

# Wait a bit
sleep 5

# 3. Check status again
echo "3. Checking status after indexing started..."
curl -s "${API_BASE}/graphrag/status" | python3 -m json.tool
echo ""
echo ""

echo "========================================="
echo "Once indexing is complete, test queries:"
echo "========================================="
echo ""
echo "curl -X POST ${API_BASE}/graphrag/query \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"query\": \"Are any directors of Apex Holdings connected to sanctioned entities?\"}'"
echo ""
