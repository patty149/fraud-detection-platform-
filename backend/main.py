from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from datetime import datetime
import uvicorn

# Import our fraud detection service
from services.fraud_service import fraud_service

# ✨ NEW: Import WebSocket components
from api.routes.websocket import router as websocket_router
from services.websocket_service import streaming_service, manager

app = FastAPI(title="Fraud Detection API", version="2.0.0", description="Real-time ML-powered fraud detection system")

# Add CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✨ NEW: Include WebSocket routes
app.include_router(websocket_router, prefix="/api", tags=["WebSocket"])

class TransactionInput(BaseModel):
    user_id: int
    merchant_id: int
    amount: float
    currency: str = "USD"
    device_type: str = "mobile"
    payment_method: str = "credit_card"
    timestamp: str

@app.on_event("startup")
async def startup_event():
    """Initialize ML models on startup."""
    print("🚀 Starting Fraud Detection API...")
    result = fraud_service.initialize_models()
    if "error" in result:
        print(f"⚠️ Warning: {result['error']}")
    else:
        print("✅ Fraud detection models ready!")
    
    # ✨ NEW: Initialize WebSocket service
    print("🔌 WebSocket service initialized")
    print("📡 Real-time streaming ready!")

@app.get("/")
async def root():
    return {
        "message": "🛡️ Real-time Fraud Detection API is running!", 
        "status": "healthy",
        "version": "2.0.0",
        "features": [
            "ML-powered fraud detection", 
            "Real-time scoring", 
            "Risk categorization",
            "🆕 Live WebSocket streaming",  # NEW
            "🆕 Real-time dashboard updates"  # NEW
        ],
        # ✨ NEW: Add WebSocket status to root endpoint
        "websocket_status": {
            "active_connections": len(manager.active_connections),
            "streaming_active": streaming_service.is_streaming
        }
    }

@app.get("/health")
async def health_check():
    model_status = "trained" if fraud_service.is_model_trained else "initializing"
    return {
        "status": "healthy",
        "service": "fraud-detection-api",
        "version": "2.0.0",
        "model_status": model_status,
        # ✨ NEW: Add WebSocket health info
        "websocket": {
            "active_connections": len(manager.active_connections),
            "streaming_active": streaming_service.is_streaming,
            "status": "operational"
        }
    }

@app.get("/api/stats")
async def get_fraud_stats():
    """Get real-time fraud detection statistics."""
    stats = fraud_service.get_fraud_stats()
    if "error" in stats:
        raise HTTPException(status_code=500, detail=stats["error"])
    
    # ✨ NEW: Add WebSocket streaming stats
    stats["streaming"] = {
        "active": streaming_service.is_streaming,
        "connections": len(manager.active_connections),
        "live_stats": streaming_service.stream_stats
    }
    
    return stats

@app.get("/api/transactions")
async def get_recent_transactions(limit: int = 10):
    """Get recent transactions with fraud predictions."""
    transactions = fraud_service.get_recent_transactions(limit)
    if isinstance(transactions, dict) and "error" in transactions:
        raise HTTPException(status_code=500, detail=transactions["error"])
    
    return {
        "transactions": transactions,
        "total": len(transactions),
        "fraud_detected": sum(1 for tx in transactions if tx["status"] in ["suspicious", "fraud"]),
        # ✨ NEW: Add streaming status
        "streaming_active": streaming_service.is_streaming
    }

@app.post("/api/predict")
async def predict_fraud(transaction: TransactionInput):
    """Predict fraud for a single transaction."""
    transaction_dict = transaction.dict()
    prediction = fraud_service.predict_fraud(transaction_dict)
    
    if isinstance(prediction, dict) and "error" in prediction:
        raise HTTPException(status_code=500, detail=prediction["error"])
    
    # ✨ NEW: Send to WebSocket if streaming is active
    if streaming_service.is_streaming:
        try:
            await streaming_service.process_transaction(transaction_dict, prediction)
        except Exception as e:
            print(f"WebSocket error: {e}")
        
    return {
        "transaction": transaction_dict,
        "prediction": prediction,
        "timestamp": transaction.timestamp
    }

@app.get("/api/model/performance")
async def get_model_performance():
    """Get detailed model performance metrics."""
    performance = fraud_service.get_model_performance()
    if "error" in performance:
        raise HTTPException(status_code=500, detail=performance["error"])
    return performance

@app.get("/api/model/retrain")
async def retrain_models():
    """Trigger model retraining (for demo purposes)."""
    fraud_service.is_model_trained = False
    result = fraud_service.initialize_models()
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    
    return {
        "message": "Models retrained successfully",
        "metrics": result
    }

# Import analytics service
from services.analytics_service import analytics_service

@app.get("/api/analytics/trends")
async def get_fraud_trends(days: int = 7):
    """Get fraud detection trends and patterns."""
    trends = analytics_service.get_fraud_trends(days)
    if "error" in trends:
        raise HTTPException(status_code=500, detail=trends["error"])
    return trends

@app.get("/api/analytics/performance")
async def get_model_performance():
    """Get detailed model performance metrics."""
    performance = analytics_service.get_model_performance_metrics()
    if "error" in performance:
        raise HTTPException(status_code=500, detail=performance["error"])
    return performance

@app.get("/api/analytics/business-impact")
async def get_business_impact():
    """Get business impact and ROI metrics."""
    impact = analytics_service.get_business_impact_metrics()
    if "error" in impact:
        raise HTTPException(status_code=500, detail=impact["error"])
    return impact

@app.get("/api/analytics/alerts")
async def get_real_time_alerts():
    """Get real-time fraud alerts."""
    alerts = analytics_service.get_real_time_alerts()
    if "error" in alerts:
        raise HTTPException(status_code=500, detail=alerts["error"])
    return alerts

@app.get("/api/analytics/dashboard")
async def get_dashboard_data():
    """Get comprehensive dashboard data in one call."""
    try:
        # Get all analytics data
        trends = analytics_service.get_fraud_trends()
        performance = analytics_service.get_model_performance_metrics()
        business_impact = analytics_service.get_business_impact_metrics()
        alerts = analytics_service.get_real_time_alerts()
        
        return {
            "trends": trends,
            "performance": performance,
            "business_impact": business_impact,
            "alerts": alerts,
            "last_updated": datetime.now().isoformat(),
            # ✨ NEW: Add WebSocket streaming data
            "streaming": {
                "active": streaming_service.is_streaming,
                "connections": len(manager.active_connections),
                "stats": streaming_service.stream_stats
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard data failed: {str(e)}")

# ✨ NEW: Graceful shutdown for WebSocket connections
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    print("🛑 Shutting down Fraud Detection Platform...")
    
    # Stop streaming if active
    if websocket_service.is_streaming:
        await websocket_service.stop_streaming()
    
    # Notify all connected clients
    await manager.broadcast({
        "type": "server_shutdown",
        "message": "Server is shutting down",
        "timestamp": datetime.now().isoformat()
    })
    
    print("✅ Graceful shutdown completed")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)