"""
WebSocket routes for real-time fraud detection
Handles WebSocket connections and real-time data streaming
"""
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.websocket_service import manager, streaming_service, handle_websocket_message

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Main WebSocket endpoint for real-time fraud detection
    Handles connection, message processing, and disconnection
    """
    connection_successful = await manager.connect(websocket)
    
    if not connection_successful:
        return
    
    try:
        # Send initial connection info
        stats = streaming_service.get_stats()
        await manager.send_personal_message({
            "type": "initial_data",
            "stats": stats,
            "streaming_status": streaming_service.is_streaming,
            "message": "🚀 Connected to fraud detection stream!"
        }, websocket)
        
        # Listen for messages
        while True:
            # Receive message from frontend
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                logger.info(f"📨 Received WebSocket message: {message.get('type', 'unknown')}")
                
                # Handle the message
                await handle_websocket_message(websocket, message)
                
            except json.JSONDecodeError:
                await manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format"
                }, websocket)
                
            except Exception as e:
                logger.error(f"Error processing WebSocket message: {e}")
                await manager.send_personal_message({
                    "type": "error",
                    "message": f"Message processing error: {str(e)}"
                }, websocket)
                
    except WebSocketDisconnect:
        logger.info("🔌 WebSocket client disconnected")
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        
    finally:
        manager.disconnect(websocket)

@router.websocket("/ws/monitor")
async def monitor_websocket(websocket: WebSocket):
    """
    Monitoring WebSocket endpoint for system health
    Provides real-time system metrics and status
    """
    connection_successful = await manager.connect(websocket)
    
    if not connection_successful:
        return
    
    try:
        # Send system status
        await manager.send_personal_message({
            "type": "monitor_connected",
            "system_status": "healthy",
            "active_connections": len(manager.active_connections),
            "streaming_active": streaming_service.is_streaming,
            "message": "📊 Monitor connected successfully"
        }, websocket)
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "health_check":
                await manager.send_personal_message({
                    "type": "health_response",
                    "status": "healthy",
                    "active_connections": len(manager.active_connections),
                    "streaming_active": streaming_service.is_streaming,
                    "stats": streaming_service.get_stats()
                }, websocket)
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"Monitor WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)

# Add REST endpoints for WebSocket management
@router.get("/ws/status")
async def get_websocket_status():
    """Get current WebSocket status and statistics"""
    try:
        return {
            "active_connections": len(manager.active_connections),
            "streaming_active": streaming_service.is_streaming,
            "stats": streaming_service.get_stats(),
            "status": "healthy"
        }
    except Exception as e:
        logger.error(f"Status endpoint error: {e}")
        return {
            "status": "error",
            "error": str(e)
        }

@router.post("/ws/broadcast")
async def broadcast_message(message: dict):
    """Broadcast message to all connected WebSocket clients"""
    try:
        sent_count = await manager.broadcast(message)
        return {
            "status": "success",
            "message": "Message broadcasted to all clients",
            "active_connections": len(manager.active_connections),
            "messages_sent": sent_count
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@router.post("/ws/stream/start")
async def start_stream_api(rate: int = 30):
    """Start transaction streaming via REST API"""
    try:
        result = await streaming_service.start_streaming(rate)
        return {
            "status": "success",
            "message": f"Streaming started at {rate} transactions/minute",
            "active_connections": len(manager.active_connections),
            "result": result
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@router.post("/ws/stream/stop")
async def stop_stream_api():
    """Stop transaction streaming via REST API"""
    try:
        result = await streaming_service.stop_streaming()
        return {
            "status": "success",
            "message": "Streaming stopped",
            "final_stats": streaming_service.get_stats(),
            "result": result
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }