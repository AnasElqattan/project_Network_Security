
echo "Starting backend server..."
cd backend
pip install -r requirements.txt
python app.py &
BACKEND_PID=$!

sleep 2

echo "Opening frontend..."
cd ../frontend
python -m http.server 8000 &
FRONTEND_PID=$!

echo ""
echo "========================================="
echo "Backend running on: http://localhost:5000"
echo "Frontend running on: http://localhost:8000"
echo "========================================="
echo ""
echo "Press Ctrl+C to stop both servers"

wait $BACKEND_PID $FRONTEND_PID