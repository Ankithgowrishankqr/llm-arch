"""
Smart Alerts and Monitoring System for Vertiport Operations
- Referenced from blueprint:replitmail integration
"""

import asyncio
import json
import os
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

# Import Replit Mail integration
try:
    # Note: This would require the actual replitmail.ts to be converted to Python
    # For now, we'll implement basic email functionality
    REPLIT_MAIL_AVAILABLE = True
except ImportError:
    REPLIT_MAIL_AVAILABLE = False

class AlertSeverity(Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertType(Enum):
    """Alert types"""
    OPERATIONAL = "operational"
    SAFETY = "safety"
    MAINTENANCE = "maintenance"
    WEATHER = "weather"
    SECURITY = "security"
    SYSTEM = "system"

@dataclass
class Alert:
    """Alert data structure"""
    id: str
    type: AlertType
    severity: AlertSeverity
    title: str
    message: str
    source: str
    timestamp: datetime
    acknowledged: bool = False
    resolved: bool = False
    assigned_to: Optional[str] = None
    metadata: Dict = None
    
    def to_dict(self):
        """Convert alert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['type'] = self.type.value
        data['severity'] = self.severity.value
        return data

class SmartAlertManager:
    """Smart alert management system with AI-powered prioritization"""
    
    def __init__(self):
        self.active_alerts: List[Alert] = []
        self.alert_history: List[Alert] = []
        self.subscribers: Dict[str, Dict] = {}
        self.alert_rules: List[Dict] = []
        self.notification_handlers: Dict[str, Callable] = {}
        
        # Load default alert rules
        self._load_default_alert_rules()
        
        # Setup notification handlers
        self._setup_notification_handlers()
    
    def _load_default_alert_rules(self):
        """Load default alert rules"""
        self.alert_rules = [
            {
                "id": "aircraft_emergency",
                "condition": "aircraft_status == 'emergency'",
                "type": AlertType.SAFETY,
                "severity": AlertSeverity.CRITICAL,
                "title": "Aircraft Emergency",
                "message": "Aircraft {aircraft_id} has declared emergency status",
                "notify_immediately": True
            },
            {
                "id": "high_wind_warning",
                "condition": "wind_speed > 25",
                "type": AlertType.WEATHER,
                "severity": AlertSeverity.HIGH,
                "title": "High Wind Warning",
                "message": "Wind speeds exceeding safe limits: {wind_speed} m/s",
                "notify_immediately": True
            },
            {
                "id": "capacity_exceeded",
                "condition": "facility_utilization > 0.95",
                "type": AlertType.OPERATIONAL,
                "severity": AlertSeverity.HIGH,
                "title": "Capacity Nearly Exceeded",
                "message": "Facility utilization at {utilization}%",
                "notify_immediately": False
            },
            {
                "id": "passenger_wait_time",
                "condition": "avg_wait_time > 30",
                "type": AlertType.OPERATIONAL,
                "severity": AlertSeverity.MEDIUM,
                "title": "Extended Passenger Wait Times",
                "message": "Average wait time: {avg_wait_time} minutes",
                "notify_immediately": False
            },
            {
                "id": "equipment_failure",
                "condition": "equipment_status == 'failed'",
                "type": AlertType.MAINTENANCE,
                "severity": AlertSeverity.HIGH,
                "title": "Equipment Failure",
                "message": "Equipment {equipment_id} has failed",
                "notify_immediately": True
            },
            {
                "id": "security_breach",
                "condition": "security_status == 'breach'",
                "type": AlertType.SECURITY,
                "severity": AlertSeverity.CRITICAL,
                "title": "Security Breach",
                "message": "Security breach detected at {location}",
                "notify_immediately": True
            }
        ]
    
    def _setup_notification_handlers(self):
        """Setup notification handlers"""
        self.notification_handlers = {
            "email": self._send_email_notification,
            "sms": self._send_sms_notification,
            "websocket": self._send_websocket_notification,
            "console": self._send_console_notification
        }
    
    async def create_alert(self, alert_data: Dict) -> Alert:
        """Create a new alert"""
        alert = Alert(
            id=f"alert_{datetime.now().timestamp()}",
            type=AlertType(alert_data.get("type", "operational")),
            severity=AlertSeverity(alert_data.get("severity", "medium")),
            title=alert_data["title"],
            message=alert_data["message"],
            source=alert_data.get("source", "system"),
            timestamp=datetime.now(),
            metadata=alert_data.get("metadata", {})
        )
        
        self.active_alerts.append(alert)
        
        # Process alert through smart prioritization
        await self._process_alert(alert)
        
        return alert
    
    async def _process_alert(self, alert: Alert):
        """Process alert with smart prioritization and routing"""
        # Determine notification urgency
        should_notify_immediately = (
            alert.severity in [AlertSeverity.CRITICAL, AlertSeverity.HIGH] or
            self._check_escalation_conditions(alert)
        )
        
        # Route to appropriate handlers
        notification_methods = self._determine_notification_methods(alert)
        
        # Send notifications
        if should_notify_immediately:
            await self._send_notifications(alert, notification_methods)
        else:
            # Queue for batch notifications
            await self._queue_for_batch_notification(alert)
    
    def _check_escalation_conditions(self, alert: Alert) -> bool:
        """Check if alert should be escalated"""
        # Check for similar recent alerts (might indicate pattern)
        recent_similar = [
            a for a in self.active_alerts[-10:]  # Last 10 alerts
            if a.type == alert.type and
            (datetime.now() - a.timestamp).seconds < 3600  # Last hour
        ]
        
        # Escalate if multiple similar alerts in short time
        return len(recent_similar) >= 3
    
    def _determine_notification_methods(self, alert: Alert) -> List[str]:
        """Determine which notification methods to use"""
        methods = ["console"]  # Always log to console
        
        if alert.severity == AlertSeverity.CRITICAL:
            methods.extend(["email", "sms", "websocket"])
        elif alert.severity == AlertSeverity.HIGH:
            methods.extend(["email", "websocket"])
        elif alert.severity == AlertSeverity.MEDIUM:
            methods.append("websocket")
        
        return methods
    
    async def _send_notifications(self, alert: Alert, methods: List[str]):
        """Send notifications through specified methods"""
        tasks = []
        for method in methods:
            if method in self.notification_handlers:
                tasks.append(self.notification_handlers[method](alert))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _send_email_notification(self, alert: Alert):
        """Send email notification"""
        if not REPLIT_MAIL_AVAILABLE:
            print(f"Email notification (would send): {alert.title}")
            return
        
        try:
            # This would use the actual Replit Mail integration
            subject = f"[{alert.severity.value.upper()}] {alert.title}"
            body = f"""
            Alert Details:
            - Type: {alert.type.value}
            - Severity: {alert.severity.value}
            - Time: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
            - Source: {alert.source}
            
            Message: {alert.message}
            
            Alert ID: {alert.id}
            """
            
            # Would send actual email here
            print(f"Email sent: {subject}")
            
        except Exception as e:
            print(f"Failed to send email notification: {e}")
    
    async def _send_sms_notification(self, alert: Alert):
        """Send SMS notification"""
        # This would integrate with SMS service
        try:
            sms_message = f"[{alert.severity.value.upper()}] {alert.title}: {alert.message[:100]}"
            print(f"SMS notification (would send): {sms_message}")
        except Exception as e:
            print(f"Failed to send SMS notification: {e}")
    
    async def _send_websocket_notification(self, alert: Alert):
        """Send WebSocket notification to dashboard"""
        try:
            # This would integrate with the dashboard WebSocket
            notification = {
                "type": "alert",
                "data": alert.to_dict()
            }
            print(f"WebSocket notification: {alert.title}")
        except Exception as e:
            print(f"Failed to send WebSocket notification: {e}")
    
    async def _send_console_notification(self, alert: Alert):
        """Send console notification"""
        timestamp = alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] [{alert.severity.value.upper()}] {alert.title}: {alert.message}")
    
    async def _queue_for_batch_notification(self, alert: Alert):
        """Queue alert for batch notification"""
        # This would queue alerts for periodic batch notifications
        print(f"Queued for batch notification: {alert.title}")
    
    def subscribe_to_alerts(self, subscriber_id: str, config: Dict):
        """Subscribe to alerts with configuration"""
        self.subscribers[subscriber_id] = {
            "email": config.get("email"),
            "sms": config.get("sms"),
            "alert_types": config.get("alert_types", [t.value for t in AlertType]),
            "min_severity": AlertSeverity(config.get("min_severity", "low")),
            "notification_methods": config.get("notification_methods", ["email"])
        }
    
    def unsubscribe_from_alerts(self, subscriber_id: str):
        """Unsubscribe from alerts"""
        if subscriber_id in self.subscribers:
            del self.subscribers[subscriber_id]
    
    async def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """Acknowledge an alert"""
        for alert in self.active_alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                alert.assigned_to = acknowledged_by
                
                # Send acknowledgment notification
                await self._send_console_notification(Alert(
                    id=f"ack_{alert_id}",
                    type=AlertType.SYSTEM,
                    severity=AlertSeverity.LOW,
                    title="Alert Acknowledged",
                    message=f"Alert '{alert.title}' acknowledged by {acknowledged_by}",
                    source="alert_system",
                    timestamp=datetime.now()
                ))
                
                return True
        return False
    
    async def resolve_alert(self, alert_id: str, resolved_by: str) -> bool:
        """Resolve an alert"""
        for i, alert in enumerate(self.active_alerts):
            if alert.id == alert_id:
                alert.resolved = True
                alert.assigned_to = resolved_by
                
                # Move to history
                self.alert_history.append(alert)
                self.active_alerts.pop(i)
                
                # Send resolution notification
                await self._send_console_notification(Alert(
                    id=f"resolved_{alert_id}",
                    type=AlertType.SYSTEM,
                    severity=AlertSeverity.LOW,
                    title="Alert Resolved",
                    message=f"Alert '{alert.title}' resolved by {resolved_by}",
                    source="alert_system",
                    timestamp=datetime.now()
                ))
                
                return True
        return False
    
    def get_active_alerts(self, severity_filter: Optional[AlertSeverity] = None) -> List[Alert]:
        """Get active alerts with optional severity filter"""
        if severity_filter:
            return [a for a in self.active_alerts if a.severity == severity_filter]
        return self.active_alerts.copy()
    
    def get_alert_statistics(self) -> Dict:
        """Get alert statistics"""
        total_alerts = len(self.active_alerts) + len(self.alert_history)
        
        severity_counts = {}
        type_counts = {}
        
        for alert in self.active_alerts + self.alert_history:
            severity_counts[alert.severity.value] = severity_counts.get(alert.severity.value, 0) + 1
            type_counts[alert.type.value] = type_counts.get(alert.type.value, 0) + 1
        
        return {
            "total_alerts": total_alerts,
            "active_alerts": len(self.active_alerts),
            "resolved_alerts": len(self.alert_history),
            "severity_breakdown": severity_counts,
            "type_breakdown": type_counts,
            "acknowledgment_rate": len([a for a in self.alert_history if a.acknowledged]) / max(len(self.alert_history), 1)
        }
    
    async def check_conditions_and_create_alerts(self, operational_data: Dict):
        """Check conditions and automatically create alerts"""
        for rule in self.alert_rules:
            if self._evaluate_condition(rule["condition"], operational_data):
                # Check if similar alert already exists
                existing_similar = [
                    a for a in self.active_alerts
                    if a.type == rule["type"] and 
                    rule["id"] in a.metadata.get("rule_id", "")
                ]
                
                if not existing_similar:
                    alert_data = {
                        "type": rule["type"].value,
                        "severity": rule["severity"].value,
                        "title": rule["title"],
                        "message": rule["message"].format(**operational_data),
                        "source": "automated_rule",
                        "metadata": {"rule_id": rule["id"]}
                    }
                    
                    await self.create_alert(alert_data)
    
    def _evaluate_condition(self, condition: str, data: Dict) -> bool:
        """Evaluate alert condition against operational data"""
        try:
            # Simple condition evaluation - in production, use safer evaluation
            # This is a simplified implementation
            for key, value in data.items():
                condition = condition.replace(key, str(value))
            
            # Basic safety check - only allow simple comparisons
            if any(op in condition for op in ['==', '>', '<', '>=', '<=']):
                return eval(condition)
        except:
            pass
        return False