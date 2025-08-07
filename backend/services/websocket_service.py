"""
Simplified and robust WebSocket service for real-time fraud detection
Fixed connection handling and error management
"""
import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Set
from fastapi import WebSocket, WebSocketDisconnect

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ConnectionManager:
    """Simple and robust WebSocket connection manager"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection"""
        try:
            await websocket.accept()
            self.active_connections.add(websocket)
            logger.info(f"✅ WebSocket connected. Total: {len(self.active_connections)}")
            return True
        except Exception as e:
            logger.error(f"❌ Connection failed: {e}")
            return False
        
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection safely"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"🔌 WebSocket disconnected. Total: {len(self.active_connections)}")
            
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to specific WebSocket connection with error handling"""
        if websocket not in self.active_connections:
            return False
            
        try:
            await websocket.send_text(json.dumps(message))
            return True
        except Exception as e:
            logger.warning(f"Failed to send message, removing connection: {e}")
            self.disconnect(websocket)
            return False
            
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        if not self.active_connections:
            logger.info("📡 No active connections for broadcast")
            return 0
            
        message["timestamp"] = datetime.now().isoformat()
        message["active_connections"] = len(self.active_connections)
        
        successful_sends = 0
        failed_connections = set()
        
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(json.dumps(message))
                successful_sends += 1
            except Exception as e:
                logger.warning(f"Broadcast failed to connection: {e}")
                failed_connections.add(connection)
                
        # Clean up failed connections
        for connection in failed_connections:
            self.disconnect(connection)
            
        logger.info(f"📡 Broadcast sent to {successful_sends} connections")
        return successful_sends

# Global connection manager instance
manager = ConnectionManager()

class StreamingService:
    """Simplified streaming service for transaction processing"""
    
    def __init__(self):
        self.is_streaming = False
        self.stream_stats = {
            "total_transactions": 0,
            "fraud_detected": 0,
            "fraud_percentage": 0.0,
            "last_update": None
        }
        
    async def start_streaming(self, rate: int = 30):
        """Start streaming with rate"""
        if self.is_streaming:
            logger.info("⚠️ Streaming already active")
            return {"status": "already_active"}
            
        self.is_streaming = True
        await manager.broadcast({
            "type": "stream_started",
            "rate": rate,
            "message": f"🚀 Streaming started at {rate} transactions/minute"
        })
        
        logger.info(f"🚀 Streaming started at {rate}/min")
        return {"status": "started", "rate": rate}
        
    async def stop_streaming(self):
        """Stop streaming"""
        if not self.is_streaming:
            return {"status": "not_active"}
            
        self.is_streaming = False
        await manager.broadcast({
            "type": "stream_stopped",
            "final_stats": self.stream_stats.copy(),
            "message": "⏹️ Streaming stopped"
        })
        
        logger.info("⏹️ Streaming stopped")
        return {"status": "stopped", "final_stats": self.stream_stats}
        
    async def process_transaction(self, transaction: dict, prediction: dict):
        """Process transaction and update stats"""
        self.stream_stats["total_transactions"] += 1
        
        if prediction.get("fraud_prediction", False):
            self.stream_stats["fraud_detected"] += 1
            
        # Calculate fraud percentage
        if self.stream_stats["total_transactions"] > 0:
            self.stream_stats["fraud_percentage"] = (
                self.stream_stats["fraud_detected"] / 
                self.stream_stats["total_transactions"] * 100
            )
            
        self.stream_stats["last_update"] = datetime.now().isoformat()
        
        # Broadcast transaction update
        await manager.broadcast({
            "type": "transaction_processed",
            "transaction": transaction,
            "prediction": prediction,
            "stats": self.stream_stats.copy()
        })
        
        logger.info(f"📊 Transaction processed. Total: {self.stream_stats['total_transactions']}")
        
    def get_stats(self):
        """Get current statistics"""
        return self.stream_stats.copy()
        
    def reset_stats(self):
        """Reset statistics"""
        self.stream_stats = {
            "total_transactions": 0,
            "fraud_detected": 0,
            "fraud_percentage": 0.0,
            "last_update": None
        }
        logger.info("📊 Statistics reset")

# Global streaming service instance
streaming_service = StreamingService()

async def handle_websocket_message(websocket: WebSocket, message: dict):
    """Handle WebSocket messages with proper error handling"""
    message_type = message.get("type", "unknown")
    
    try:
        if message_type == "start_stream":
            rate = message.get("data", {}).get("rate", 30)
            result = await streaming_service.start_streaming(rate)
            await manager.send_personal_message({
                "type": "command_response",
                "command": "start_stream",
                "result": result
            }, websocket)
            
        elif message_type == "stop_stream":
            result = await streaming_service.stop_streaming()
            await manager.send_personal_message({
                "type": "command_response",
                "command": "stop_stream", 
                "result": result
            }, websocket)
            
        elif message_type == "get_stats":
            stats = streaming_service.get_stats()
            await manager.send_personal_message({
                "type": "stats_response",
                "stats": stats
            }, websocket)
            
        elif message_type == "ping":
            await manager.send_personal_message({
                "type": "pong",
                "timestamp": datetime.now().isoformat()
            }, websocket)
            
        else:
            await manager.send_personal_message({
                "type": "error",
                "message": f"Unknown command: {message_type}"
            }, websocket)
            
    except Exception as e:
        logger.error(f"Error handling message: {e}")
        await manager.send_personal_message({
            "type": "error", 
            "message": f"Command failed: {str(e)}"
        }, websocket)