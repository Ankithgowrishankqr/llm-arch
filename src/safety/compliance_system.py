"""
Safety and Regulatory Compliance System for Vertiport Operations
Tracks regulatory requirements, safety incidents, and compliance metrics
"""

import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

class ComplianceStatus(Enum):
    """Compliance status levels"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PENDING = "pending"
    EXPIRED = "expired"
    WARNING = "warning"

class IncidentSeverity(Enum):
    """Safety incident severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RegulationType(Enum):
    """Types of regulatory requirements"""
    FAA = "faa"
    EASA = "easa"
    ICAO = "icao"
    LOCAL = "local"
    SAFETY = "safety"
    ENVIRONMENTAL = "environmental"
    SECURITY = "security"

@dataclass
class ComplianceRequirement:
    """Regulatory compliance requirement"""
    id: str
    title: str
    regulation_type: RegulationType
    description: str
    authority: str
    effective_date: datetime
    renewal_period_days: Optional[int]
    next_review_date: Optional[datetime]
    status: ComplianceStatus
    responsible_person: str
    documents_required: List[str]
    evidence_files: List[str]
    compliance_notes: str

@dataclass
class SafetyIncident:
    """Safety incident record"""
    id: str
    incident_type: str
    severity: IncidentSeverity
    title: str
    description: str
    location: str
    incident_date: datetime
    reported_date: datetime
    reported_by: str
    investigated_by: Optional[str]
    status: str  # reported, investigating, closed
    root_cause: Optional[str]
    corrective_actions: List[str]
    lessons_learned: str
    cost_impact: Optional[float]
    injured_personnel: int
    aircraft_involved: Optional[str]

class SafetyComplianceManager:
    """Central safety and compliance management system"""
    
    def __init__(self):
        self.compliance_requirements: Dict[str, ComplianceRequirement] = {}
        self.safety_incidents: Dict[str, SafetyIncident] = {}
        self.audit_history: List[Dict] = []
        self.certifications: Dict[str, Dict] = {}
        
        # Initialize default compliance requirements
        self._initialize_compliance_requirements()
        
        # Initialize safety metrics
        self.safety_metrics = {
            "days_since_last_incident": 0,
            "total_incidents_ytd": 0,
            "compliance_score": 100.0,
            "open_findings": 0
        }
    
    def _initialize_compliance_requirements(self):
        """Initialize default compliance requirements"""
        default_requirements = [
            {
                "title": "Part 135 Operating Certificate",
                "regulation_type": RegulationType.FAA,
                "description": "Air carrier operating certificate for commercial operations",
                "authority": "Federal Aviation Administration",
                "renewal_period_days": 365,
                "responsible_person": "Chief Pilot",
                "documents_required": ["Operating Manual", "Training Records", "Maintenance Program"]
            },
            {
                "title": "Airport Operating License", 
                "regulation_type": RegulationType.LOCAL,
                "description": "Local airport operating license and permits",
                "authority": "Local Aviation Authority",
                "renewal_period_days": 730,
                "responsible_person": "Airport Manager",
                "documents_required": ["Environmental Impact Assessment", "Safety Management System"]
            },
            {
                "title": "ICAO Annex 14 Compliance",
                "regulation_type": RegulationType.ICAO,
                "description": "Aerodrome design and operations standards",
                "authority": "International Civil Aviation Organization",
                "renewal_period_days": 1095,
                "responsible_person": "Safety Manager",
                "documents_required": ["Aerodrome Manual", "Emergency Response Plan"]
            },
            {
                "title": "Environmental Noise Compliance",
                "regulation_type": RegulationType.ENVIRONMENTAL,
                "description": "Noise monitoring and mitigation requirements",
                "authority": "Environmental Protection Agency",
                "renewal_period_days": 365,
                "responsible_person": "Environmental Officer",
                "documents_required": ["Noise Monitoring Report", "Community Engagement Records"]
            },
            {
                "title": "Security Screening Certification",
                "regulation_type": RegulationType.SECURITY,
                "description": "TSA security screening procedures and certification",
                "authority": "Transportation Security Administration",
                "renewal_period_days": 365,
                "responsible_person": "Security Manager",
                "documents_required": ["Security Program", "Personnel Background Checks"]
            }
        ]
        
        for req_data in default_requirements:
            requirement = ComplianceRequirement(
                id=str(uuid.uuid4()),
                title=req_data["title"],
                regulation_type=req_data["regulation_type"],
                description=req_data["description"],
                authority=req_data["authority"],
                effective_date=datetime.now() - timedelta(days=30),
                renewal_period_days=req_data["renewal_period_days"],
                next_review_date=datetime.now() + timedelta(days=req_data["renewal_period_days"] - 30),
                status=ComplianceStatus.COMPLIANT,
                responsible_person=req_data["responsible_person"],
                documents_required=req_data["documents_required"],
                evidence_files=[],
                compliance_notes=""
            )
            
            self.compliance_requirements[requirement.id] = requirement
    
    def add_compliance_requirement(self, requirement_data: Dict) -> ComplianceRequirement:
        """Add new compliance requirement"""
        requirement = ComplianceRequirement(
            id=str(uuid.uuid4()),
            title=requirement_data["title"],
            regulation_type=RegulationType(requirement_data["regulation_type"]),
            description=requirement_data["description"],
            authority=requirement_data["authority"],
            effective_date=datetime.fromisoformat(requirement_data.get("effective_date", datetime.now().isoformat())),
            renewal_period_days=requirement_data.get("renewal_period_days"),
            next_review_date=datetime.fromisoformat(requirement_data["next_review_date"]) if "next_review_date" in requirement_data else None,
            status=ComplianceStatus(requirement_data.get("status", "pending")),
            responsible_person=requirement_data["responsible_person"],
            documents_required=requirement_data.get("documents_required", []),
            evidence_files=requirement_data.get("evidence_files", []),
            compliance_notes=requirement_data.get("compliance_notes", "")
        )
        
        self.compliance_requirements[requirement.id] = requirement
        return requirement
    
    def update_compliance_status(self, requirement_id: str, status: ComplianceStatus, notes: str = "") -> bool:
        """Update compliance status for a requirement"""
        if requirement_id not in self.compliance_requirements:
            return False
        
        requirement = self.compliance_requirements[requirement_id]
        requirement.status = status
        requirement.compliance_notes = notes
        
        # Update next review date if needed
        if status == ComplianceStatus.COMPLIANT and requirement.renewal_period_days:
            requirement.next_review_date = datetime.now() + timedelta(days=requirement.renewal_period_days)
        
        return True
    
    def report_safety_incident(self, incident_data: Dict) -> SafetyIncident:
        """Report a new safety incident"""
        incident = SafetyIncident(
            id=str(uuid.uuid4()),
            incident_type=incident_data["incident_type"],
            severity=IncidentSeverity(incident_data["severity"]),
            title=incident_data["title"],
            description=incident_data["description"],
            location=incident_data["location"],
            incident_date=datetime.fromisoformat(incident_data["incident_date"]),
            reported_date=datetime.now(),
            reported_by=incident_data["reported_by"],
            investigated_by=None,
            status="reported",
            root_cause=None,
            corrective_actions=[],
            lessons_learned="",
            cost_impact=incident_data.get("cost_impact"),
            injured_personnel=incident_data.get("injured_personnel", 0),
            aircraft_involved=incident_data.get("aircraft_involved")
        )
        
        self.safety_incidents[incident.id] = incident
        
        # Update safety metrics
        self._update_safety_metrics()
        
        return incident
    
    def investigate_incident(self, incident_id: str, investigator: str) -> bool:
        """Assign investigator to incident"""
        if incident_id not in self.safety_incidents:
            return False
        
        incident = self.safety_incidents[incident_id]
        incident.investigated_by = investigator
        incident.status = "investigating"
        
        return True
    
    def close_incident(self, incident_id: str, closure_data: Dict) -> bool:
        """Close safety incident with findings"""
        if incident_id not in self.safety_incidents:
            return False
        
        incident = self.safety_incidents[incident_id]
        incident.status = "closed"
        incident.root_cause = closure_data.get("root_cause", "")
        incident.corrective_actions = closure_data.get("corrective_actions", [])
        incident.lessons_learned = closure_data.get("lessons_learned", "")
        
        if "cost_impact" in closure_data:
            incident.cost_impact = closure_data["cost_impact"]
        
        self._update_safety_metrics()
        
        return True
    
    def _update_safety_metrics(self):
        """Update safety metrics based on current incidents"""
        now = datetime.now()
        
        # Calculate days since last incident
        recent_incidents = [
            incident for incident in self.safety_incidents.values()
            if incident.severity in [IncidentSeverity.MEDIUM, IncidentSeverity.HIGH, IncidentSeverity.CRITICAL]
        ]
        
        if recent_incidents:
            last_incident_date = max(incident.incident_date for incident in recent_incidents)
            self.safety_metrics["days_since_last_incident"] = (now - last_incident_date).days
        else:
            self.safety_metrics["days_since_last_incident"] = 365  # Default high value
        
        # Count incidents this year
        year_start = datetime(now.year, 1, 1)
        ytd_incidents = [
            incident for incident in self.safety_incidents.values()
            if incident.incident_date >= year_start
        ]
        self.safety_metrics["total_incidents_ytd"] = len(ytd_incidents)
        
        # Calculate compliance score
        total_requirements = len(self.compliance_requirements)
        if total_requirements > 0:
            compliant_count = len([
                req for req in self.compliance_requirements.values()
                if req.status == ComplianceStatus.COMPLIANT
            ])
            self.safety_metrics["compliance_score"] = (compliant_count / total_requirements) * 100
        
        # Count open findings (non-compliant requirements)
        self.safety_metrics["open_findings"] = len([
            req for req in self.compliance_requirements.values()
            if req.status in [ComplianceStatus.NON_COMPLIANT, ComplianceStatus.WARNING, ComplianceStatus.EXPIRED]
        ])
    
    def get_compliance_dashboard(self) -> Dict:
        """Get compliance dashboard data"""
        now = datetime.now()
        thirty_days = now + timedelta(days=30)
        
        dashboard = {
            "overall_status": {
                "compliance_score": self.safety_metrics["compliance_score"],
                "total_requirements": len(self.compliance_requirements),
                "compliant": 0,
                "non_compliant": 0,
                "pending": 0,
                "expiring_soon": 0,
                "overdue_requirements": 0
            },
            "upcoming_reviews": [],
            "overdue_requirements": [],
            "safety_summary": {
                "days_since_last_incident": self.safety_metrics["days_since_last_incident"],
                "total_incidents_ytd": self.safety_metrics["total_incidents_ytd"],
                "open_incidents": 0,
                "critical_incidents": 0
            },
            "action_items": []
        }
        
        # Analyze compliance requirements
        for requirement in self.compliance_requirements.values():
            status = requirement.status
            dashboard["overall_status"][status.value] += 1
            
            # Check for upcoming reviews
            if requirement.next_review_date and requirement.next_review_date <= thirty_days:
                dashboard["upcoming_reviews"].append({
                    "id": requirement.id,
                    "title": requirement.title,
                    "review_date": requirement.next_review_date.isoformat(),
                    "days_until_review": (requirement.next_review_date - now).days,
                    "responsible_person": requirement.responsible_person
                })
                
                if (requirement.next_review_date - now).days <= 7:
                    dashboard["overall_status"]["expiring_soon"] += 1
            
            # Check for overdue requirements
            if requirement.next_review_date and requirement.next_review_date < now:
                dashboard["overall_status"]["overdue_requirements"] += 1
                dashboard["overdue_requirements"].append({
                    "id": requirement.id,
                    "title": requirement.title,
                    "overdue_days": (now - requirement.next_review_date).days,
                    "responsible_person": requirement.responsible_person
                })
        
        # Analyze safety incidents
        open_incidents = [
            incident for incident in self.safety_incidents.values()
            if incident.status in ["reported", "investigating"]
        ]
        
        dashboard["safety_summary"]["open_incidents"] = len(open_incidents)
        dashboard["safety_summary"]["critical_incidents"] = len([
            incident for incident in open_incidents
            if incident.severity == IncidentSeverity.CRITICAL
        ])
        
        # Generate action items
        if dashboard["overall_status"]["overdue_requirements"] > 0:
            dashboard["action_items"].append({
                "priority": "high",
                "type": "compliance",
                "description": f"{dashboard['overall_status']['overdue_requirements']} compliance requirements are overdue",
                "action": "Review and update overdue compliance requirements"
            })
        
        if dashboard["safety_summary"]["open_incidents"] > 5:
            dashboard["action_items"].append({
                "priority": "medium",
                "type": "safety",
                "description": f"{dashboard['safety_summary']['open_incidents']} open safety incidents",
                "action": "Prioritize incident investigations and closures"
            })
        
        if dashboard["safety_summary"]["critical_incidents"] > 0:
            dashboard["action_items"].append({
                "priority": "critical",
                "type": "safety",
                "description": f"{dashboard['safety_summary']['critical_incidents']} critical safety incidents require immediate attention",
                "action": "Escalate critical incidents to senior management"
            })
        
        return dashboard
    
    def conduct_audit(self, audit_data: Dict) -> Dict:
        """Conduct compliance audit"""
        audit_record = {
            "id": str(uuid.uuid4()),
            "audit_date": datetime.now().isoformat(),
            "auditor": audit_data["auditor"],
            "audit_type": audit_data["audit_type"],
            "scope": audit_data.get("scope", "full_compliance"),
            "findings": [],
            "recommendations": [],
            "overall_rating": "pending"
        }
        
        # Sample audit findings based on current compliance status
        non_compliant_reqs = [
            req for req in self.compliance_requirements.values()
            if req.status in [ComplianceStatus.NON_COMPLIANT, ComplianceStatus.EXPIRED]
        ]
        
        for req in non_compliant_reqs:
            finding = {
                "requirement_id": req.id,
                "finding_type": "non_compliance",
                "description": f"Requirement '{req.title}' is not in compliance",
                "severity": "major" if req.regulation_type in [RegulationType.FAA, RegulationType.SAFETY] else "minor",
                "corrective_action_required": True,
                "due_date": (datetime.now() + timedelta(days=30)).isoformat()
            }
            audit_record["findings"].append(finding)
        
        # Generate recommendations
        if len(non_compliant_reqs) > 3:
            audit_record["recommendations"].append({
                "type": "process_improvement",
                "description": "Implement automated compliance tracking system",
                "priority": "high"
            })
        
        recent_incidents = [
            incident for incident in self.safety_incidents.values()
            if (datetime.now() - incident.incident_date).days <= 90
        ]
        
        if len(recent_incidents) > 2:
            audit_record["recommendations"].append({
                "type": "safety_program",
                "description": "Enhance safety training and awareness programs",
                "priority": "medium"
            })
        
        # Calculate overall rating
        total_findings = len(audit_record["findings"])
        major_findings = len([f for f in audit_record["findings"] if f["severity"] == "major"])
        
        if major_findings == 0 and total_findings <= 2:
            audit_record["overall_rating"] = "satisfactory"
        elif major_findings <= 1 and total_findings <= 5:
            audit_record["overall_rating"] = "needs_improvement"
        else:
            audit_record["overall_rating"] = "unsatisfactory"
        
        self.audit_history.append(audit_record)
        
        return audit_record
    
    def get_safety_performance_report(self, period_days: int = 90) -> Dict:
        """Generate safety performance report"""
        cutoff_date = datetime.now() - timedelta(days=period_days)
        
        # Filter incidents for the period
        period_incidents = [
            incident for incident in self.safety_incidents.values()
            if incident.incident_date >= cutoff_date
        ]
        
        report = {
            "reporting_period": {
                "start_date": cutoff_date.isoformat(),
                "end_date": datetime.now().isoformat(),
                "period_days": period_days
            },
            "incident_summary": {
                "total_incidents": len(period_incidents),
                "by_severity": {},
                "by_type": {},
                "by_location": {},
                "investigation_status": {}
            },
            "safety_metrics": {
                "incident_rate": 0.0,  # incidents per 1000 operations
                "days_since_last_major_incident": self.safety_metrics["days_since_last_incident"],
                "investigation_closure_rate": 0.0,
                "average_investigation_time": 0.0
            },
            "trends": {
                "incident_trend": "stable",  # increasing, decreasing, stable
                "severity_trend": "improving",  # improving, declining, stable
                "common_causes": []
            },
            "compliance_impact": {
                "compliance_score": self.safety_metrics["compliance_score"],
                "safety_related_findings": 0,
                "regulatory_notifications": 0
            }
        }
        
        # Analyze incidents
        if period_incidents:
            # Severity breakdown
            for incident in period_incidents:
                severity = incident.severity.value
                report["incident_summary"]["by_severity"][severity] = \
                    report["incident_summary"]["by_severity"].get(severity, 0) + 1
                
                # Type breakdown  
                incident_type = incident.incident_type
                report["incident_summary"]["by_type"][incident_type] = \
                    report["incident_summary"]["by_type"].get(incident_type, 0) + 1
                
                # Location breakdown
                location = incident.location
                report["incident_summary"]["by_location"][location] = \
                    report["incident_summary"]["by_location"].get(location, 0) + 1
                
                # Investigation status
                status = incident.status
                report["incident_summary"]["investigation_status"][status] = \
                    report["incident_summary"]["investigation_status"].get(status, 0) + 1
            
            # Calculate metrics
            # Assuming 1000 operations per month for incident rate calculation
            estimated_operations = (period_days / 30) * 1000
            report["safety_metrics"]["incident_rate"] = (len(period_incidents) / estimated_operations) * 1000
            
            # Investigation closure rate
            closed_incidents = len([i for i in period_incidents if i.status == "closed"])
            report["safety_metrics"]["investigation_closure_rate"] = closed_incidents / len(period_incidents)
        
        # Compliance impact
        safety_requirements = [
            req for req in self.compliance_requirements.values()
            if req.regulation_type == RegulationType.SAFETY
        ]
        
        non_compliant_safety = len([
            req for req in safety_requirements
            if req.status in [ComplianceStatus.NON_COMPLIANT, ComplianceStatus.WARNING]
        ])
        
        report["compliance_impact"]["safety_related_findings"] = non_compliant_safety
        
        return report
    
    def generate_regulatory_report(self, regulation_type: RegulationType) -> Dict:
        """Generate regulatory-specific compliance report"""
        requirements = [
            req for req in self.compliance_requirements.values()
            if req.regulation_type == regulation_type
        ]
        
        report = {
            "regulation_type": regulation_type.value,
            "report_date": datetime.now().isoformat(),
            "summary": {
                "total_requirements": len(requirements),
                "compliant": 0,
                "non_compliant": 0,
                "pending": 0,
                "expired": 0
            },
            "requirements_detail": [],
            "action_plan": [],
            "next_submission_date": None
        }
        
        for req in requirements:
            report["summary"][req.status.value] += 1
            
            requirement_detail = {
                "id": req.id,
                "title": req.title,
                "status": req.status.value,
                "authority": req.authority,
                "next_review": req.next_review_date.isoformat() if req.next_review_date else None,
                "responsible_person": req.responsible_person,
                "documents_status": {
                    "required": len(req.documents_required),
                    "submitted": len(req.evidence_files)
                }
            }
            
            report["requirements_detail"].append(requirement_detail)
            
            # Generate action items for non-compliant requirements
            if req.status != ComplianceStatus.COMPLIANT:
                action_item = {
                    "requirement_id": req.id,
                    "action_required": f"Address {req.status.value} status for {req.title}",
                    "priority": "high" if req.status == ComplianceStatus.NON_COMPLIANT else "medium",
                    "responsible_person": req.responsible_person,
                    "target_date": (datetime.now() + timedelta(days=30)).isoformat()
                }
                report["action_plan"].append(action_item)
        
        # Determine next submission date (earliest review date)
        upcoming_reviews = [
            req.next_review_date for req in requirements
            if req.next_review_date and req.next_review_date > datetime.now()
        ]
        
        if upcoming_reviews:
            report["next_submission_date"] = min(upcoming_reviews).isoformat()
        
        return report