#!/bin/bash
# Khởi động tool xếp đồ nội thất 3D.
# Dùng: nháy đúp file này (macOS) hoặc chạy: ./serve.command
cd "$(dirname "$0")"
PORT=8765
URL="http://127.0.0.1:$PORT/furniture_tool/"
echo "=============================================="
echo "  Tool xếp đồ nội thất: $URL"
echo "  (mở trình duyệt; tắt bằng Ctrl+C)"
echo "=============================================="
open "$URL" 2>/dev/null || true
python3 -m http.server "$PORT"
