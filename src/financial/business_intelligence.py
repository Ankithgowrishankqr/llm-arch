"""
Financial and Business Intelligence Module for Vertiport Operations
Revenue optimization, cost analysis, ROI calculations, and dynamic pricing
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class RevenueStream(Enum):
    """Revenue stream types"""
    LANDING_FEES = "landing_fees"
    PASSENGER_FEES = "passenger_fees"
    CHARGING_SERVICES = "charging_services"
    PARKING_FEES = "parking_fees"
    MAINTENANCE_SERVICES = "maintenance_services"
    RETAIL_CONCESSIONS = "retail_concessions"
    ADVERTISING = "advertising"
    OTHER = "other"

class CostCategory(Enum):
    """Cost category types"""
    OPERATIONS = "operations"
    MAINTENANCE = "maintenance"
    UTILITIES = "utilities"
    PERSONNEL = "personnel"
    INSURANCE = "insurance"
    REGULATORY = "regulatory"
    DEPRECIATION = "depreciation"
    MARKETING = "marketing"

@dataclass
class FinancialTransaction:
    """Financial transaction record"""
    id: str
    transaction_date: datetime
    amount: float
    transaction_type: str  # revenue, expense
    category: str
    description: str
    aircraft_id: Optional[str] = None
    passenger_count: Optional[int] = None
    reference_id: Optional[str] = None

@dataclass
class PricingRule:
    """Dynamic pricing rule"""
    id: str
    service_type: str
    base_price: float
    demand_multiplier: float
    time_multiplier: Dict[str, float]  # hour-based pricing
    weather_adjustment: float
    seasonal_adjustment: float
    minimum_price: float
    maximum_price: float
    active: bool

class FinancialManager:
    """Central financial management and business intelligence system"""
    
    def __init__(self):
        self.transactions: List[FinancialTransaction] = []
        self.pricing_rules: Dict[str, PricingRule] = {}
        self.budget_allocations: Dict[str, float] = {}
        self.kpis: Dict[str, float] = {}
        
        # Initialize default pricing rules and budgets
        self._initialize_pricing_rules()
        self._initialize_budget_allocations()
    
    def _initialize_pricing_rules(self):
        """Initialize default pricing rules"""
        pricing_data = [
            {
                "service_type": "landing_fee",
                "base_price": 150.0,
                "demand_multiplier": 1.5,
                "time_multiplier": {
                    "peak": 1.3,     # 7-9 AM, 5-7 PM
                    "standard": 1.0, # 9 AM - 5 PM
                    "off_peak": 0.8  # 7 PM - 7 AM
                },
                "weather_adjustment": 0.1,
                "seasonal_adjustment": 0.05,
                "minimum_price": 100.0,
                "maximum_price": 300.0
            },
            {
                "service_type": "passenger_fee",
                "base_price": 25.0,
                "demand_multiplier": 1.2,
                "time_multiplier": {
                    "peak": 1.2,
                    "standard": 1.0,
                    "off_peak": 0.9
                },
                "weather_adjustment": 0.05,
                "seasonal_adjustment": 0.03,
                "minimum_price": 15.0,
                "maximum_price": 50.0
            },
            {
                "service_type": "charging_service",
                "base_price": 0.35,  # per kWh
                "demand_multiplier": 1.4,
                "time_multiplier": {
                    "peak": 1.5,
                    "standard": 1.0,
                    "off_peak": 0.7
                },
                "weather_adjustment": 0.02,
                "seasonal_adjustment": 0.08,
                "minimum_price": 0.25,
                "maximum_price": 0.75
            },
            {
                "service_type": "parking_fee",
                "base_price": 5.0,  # per hour
                "demand_multiplier": 1.3,
                "time_multiplier": {
                    "peak": 1.4,
                    "standard": 1.0,
                    "off_peak": 0.6
                },
                "weather_adjustment": 0.1,
                "seasonal_adjustment": 0.05,
                "minimum_price": 2.0,
                "maximum_price": 15.0
            }
        ]
        
        for rule_data in pricing_data:
            rule = PricingRule(
                id=str(uuid.uuid4()),
                service_type=rule_data["service_type"],
                base_price=rule_data["base_price"],
                demand_multiplier=rule_data["demand_multiplier"],
                time_multiplier=rule_data["time_multiplier"],
                weather_adjustment=rule_data["weather_adjustment"],
                seasonal_adjustment=rule_data["seasonal_adjustment"],
                minimum_price=rule_data["minimum_price"],
                maximum_price=rule_data["maximum_price"],
                active=True
            )
            self.pricing_rules[rule.id] = rule
    
    def _initialize_budget_allocations(self):
        """Initialize default budget allocations"""
        self.budget_allocations = {
            "operations": 2500000.0,      # $2.5M annually
            "maintenance": 800000.0,       # $800K annually
            "personnel": 3200000.0,        # $3.2M annually  
            "utilities": 600000.0,         # $600K annually
            "insurance": 400000.0,         # $400K annually
            "regulatory": 200000.0,        # $200K annually
            "marketing": 300000.0,         # $300K annually
            "depreciation": 1000000.0,     # $1M annually
            "contingency": 500000.0        # $500K annually
        }
    
    def calculate_dynamic_price(self, service_type: str, context: Dict) -> Dict[str, float]:
        """Calculate dynamic price based on current conditions"""
        # Find applicable pricing rule
        rule = None
        for pricing_rule in self.pricing_rules.values():
            if pricing_rule.service_type == service_type and pricing_rule.active:
                rule = pricing_rule
                break
        
        if not rule:
            return {"error": "No pricing rule found for service type"}
        
        # Start with base price
        price = rule.base_price
        
        # Apply demand multiplier
        demand_level = context.get("demand_level", "standard")
        if demand_level == "high":
            price *= rule.demand_multiplier
        elif demand_level == "low":
            price *= (2.0 - rule.demand_multiplier)  # Discount for low demand
        
        # Apply time-based multiplier
        current_hour = context.get("hour", datetime.now().hour)
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            time_category = "peak"
        elif 9 < current_hour < 17:
            time_category = "standard"
        else:
            time_category = "off_peak"
        
        price *= rule.time_multiplier.get(time_category, 1.0)
        
        # Apply weather adjustment
        weather_severity = context.get("weather_severity", 0)  # 0-10 scale
        if weather_severity > 5:
            price *= (1.0 + rule.weather_adjustment)
        elif weather_severity < 3:
            price *= (1.0 - rule.weather_adjustment)
        
        # Apply seasonal adjustment
        current_month = context.get("month", datetime.now().month)
        if current_month in [6, 7, 8, 12]:  # Summer and December (holiday travel)
            price *= (1.0 + rule.seasonal_adjustment)
        elif current_month in [1, 2, 9, 10]:  # Slower months
            price *= (1.0 - rule.seasonal_adjustment)
        
        # Ensure price stays within bounds
        price = max(rule.minimum_price, min(price, rule.maximum_price))
        
        return {
            "service_type": service_type,
            "calculated_price": round(price, 2),
            "base_price": rule.base_price,
            "adjustments": {
                "demand_adjustment": demand_level,
                "time_adjustment": time_category,
                "weather_impact": weather_severity,
                "seasonal_impact": current_month
            }
        }
    
    def record_transaction(self, transaction_data: Dict) -> FinancialTransaction:
        """Record a financial transaction"""
        transaction = FinancialTransaction(
            id=str(uuid.uuid4()),
            transaction_date=datetime.fromisoformat(transaction_data.get("transaction_date", datetime.now().isoformat())),
            amount=transaction_data["amount"],
            transaction_type=transaction_data["transaction_type"],
            category=transaction_data["category"],
            description=transaction_data["description"],
            aircraft_id=transaction_data.get("aircraft_id"),
            passenger_count=transaction_data.get("passenger_count"),
            reference_id=transaction_data.get("reference_id")
        )
        
        self.transactions.append(transaction)
        
        # Update KPIs
        self._update_financial_kpis()
        
        return transaction
    
    def _update_financial_kpis(self):
        """Update financial KPIs based on transactions"""
        now = datetime.now()
        
        # Current month transactions
        month_start = datetime(now.year, now.month, 1)
        month_transactions = [
            t for t in self.transactions
            if t.transaction_date >= month_start
        ]
        
        # Current year transactions  
        year_start = datetime(now.year, 1, 1)
        year_transactions = [
            t for t in self.transactions
            if t.transaction_date >= year_start
        ]
        
        # Calculate revenue and expenses
        monthly_revenue = sum(t.amount for t in month_transactions if t.transaction_type == "revenue")
        monthly_expenses = sum(t.amount for t in month_transactions if t.transaction_type == "expense")
        
        yearly_revenue = sum(t.amount for t in year_transactions if t.transaction_type == "revenue")
        yearly_expenses = sum(t.amount for t in year_transactions if t.transaction_type == "expense")
        
        # Update KPIs
        self.kpis.update({
            "monthly_revenue": monthly_revenue,
            "monthly_expenses": monthly_expenses,
            "monthly_profit": monthly_revenue - monthly_expenses,
            "yearly_revenue": yearly_revenue,
            "yearly_expenses": yearly_expenses,
            "yearly_profit": yearly_revenue - yearly_expenses,
            "profit_margin": (yearly_revenue - yearly_expenses) / yearly_revenue * 100 if yearly_revenue > 0 else 0,
            "revenue_per_aircraft": yearly_revenue / len(set(t.aircraft_id for t in year_transactions if t.aircraft_id)) if year_transactions else 0,
            "average_transaction_value": yearly_revenue / len([t for t in year_transactions if t.transaction_type == "revenue"]) if year_transactions else 0
        })
    
    def generate_financial_report(self, period_days: int = 30) -> Dict:
        """Generate comprehensive financial report"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)
        
        # Filter transactions for period
        period_transactions = [
            t for t in self.transactions
            if start_date <= t.transaction_date <= end_date
        ]
        
        report = {
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "period_days": period_days
            },
            "summary": {
                "total_revenue": 0.0,
                "total_expenses": 0.0,
                "net_profit": 0.0,
                "transaction_count": len(period_transactions)
            },
            "revenue_breakdown": {},
            "expense_breakdown": {},
            "key_metrics": {},
            "trends": {},
            "recommendations": []
        }
        
        # Calculate revenue and expense breakdowns
        for transaction in period_transactions:
            if transaction.transaction_type == "revenue":
                report["summary"]["total_revenue"] += transaction.amount
                category = transaction.category
                report["revenue_breakdown"][category] = report["revenue_breakdown"].get(category, 0) + transaction.amount
            else:
                report["summary"]["total_expenses"] += transaction.amount
                category = transaction.category
                report["expense_breakdown"][category] = report["expense_breakdown"].get(category, 0) + transaction.amount
        
        report["summary"]["net_profit"] = report["summary"]["total_revenue"] - report["summary"]["total_expenses"]
        
        # Key metrics
        if report["summary"]["total_revenue"] > 0:
            report["key_metrics"]["profit_margin"] = (report["summary"]["net_profit"] / report["summary"]["total_revenue"]) * 100
        else:
            report["key_metrics"]["profit_margin"] = 0.0
        
        # Calculate per-aircraft metrics
        aircraft_transactions = [t for t in period_transactions if t.aircraft_id]
        unique_aircraft = len(set(t.aircraft_id for t in aircraft_transactions))
        if unique_aircraft > 0:
            report["key_metrics"]["revenue_per_aircraft"] = report["summary"]["total_revenue"] / unique_aircraft
        
        # Calculate passenger metrics
        passenger_transactions = [t for t in period_transactions if t.passenger_count]
        total_passengers = sum(t.passenger_count for t in passenger_transactions)
        if total_passengers > 0:
            report["key_metrics"]["revenue_per_passenger"] = report["summary"]["total_revenue"] / total_passengers
        
        # Generate recommendations
        if report["key_metrics"]["profit_margin"] < 10:
            report["recommendations"].append({
                "type": "profitability",
                "priority": "high",
                "description": "Low profit margin detected",
                "action": "Review pricing strategy and cost optimization opportunities"
            })
        
        largest_expense = max(report["expense_breakdown"].items(), key=lambda x: x[1]) if report["expense_breakdown"] else None
        if largest_expense and largest_expense[1] > report["summary"]["total_revenue"] * 0.4:
            report["recommendations"].append({
                "type": "cost_control",
                "priority": "medium",
                "description": f"High {largest_expense[0]} expenses",
                "action": f"Investigate and optimize {largest_expense[0]} costs"
            })
        
        return report
    
    def calculate_roi(self, investment_data: Dict) -> Dict:
        """Calculate ROI for infrastructure investments"""
        investment_amount = investment_data["investment_amount"]
        annual_revenue_increase = investment_data.get("annual_revenue_increase", 0)
        annual_cost_savings = investment_data.get("annual_cost_savings", 0)
        investment_life_years = investment_data.get("investment_life_years", 10)
        
        annual_benefit = annual_revenue_increase + annual_cost_savings
        
        # Simple ROI calculation
        total_benefits = annual_benefit * investment_life_years
        roi_percentage = ((total_benefits - investment_amount) / investment_amount) * 100
        
        # Payback period
        payback_years = investment_amount / annual_benefit if annual_benefit > 0 else float('inf')
        
        # NPV calculation (simplified, assuming 8% discount rate)
        discount_rate = 0.08
        npv = -investment_amount
        for year in range(1, investment_life_years + 1):
            npv += annual_benefit / ((1 + discount_rate) ** year)
        
        return {
            "investment_amount": investment_amount,
            "annual_benefit": annual_benefit,
            "roi_percentage": round(roi_percentage, 2),
            "payback_period_years": round(payback_years, 2) if payback_years != float('inf') else "Never",
            "npv": round(npv, 2),
            "recommendation": "Proceed" if roi_percentage > 15 and payback_years < 7 else "Review carefully"
        }
    
    def optimize_pricing_strategy(self, historical_data: List[Dict]) -> Dict:
        """Optimize pricing strategy based on historical performance"""
        if not historical_data:
            return {"error": "No historical data provided"}
        
        optimization = {
            "current_performance": {},
            "optimization_opportunities": [],
            "recommended_changes": [],
            "expected_impact": {}
        }
        
        # Analyze current performance by service type
        service_performance = {}
        for data_point in historical_data:
            service_type = data_point.get("service_type")
            if service_type:
                if service_type not in service_performance:
                    service_performance[service_type] = {
                        "transactions": 0,
                        "total_revenue": 0.0,
                        "average_price": 0.0,
                        "demand_elasticity": 0.0
                    }
                
                service_performance[service_type]["transactions"] += 1
                service_performance[service_type]["total_revenue"] += data_point.get("revenue", 0)
        
        # Calculate averages
        for service_type, performance in service_performance.items():
            if performance["transactions"] > 0:
                performance["average_price"] = performance["total_revenue"] / performance["transactions"]
        
        optimization["current_performance"] = service_performance
        
        # Identify optimization opportunities
        for service_type, performance in service_performance.items():
            # Find corresponding pricing rule
            rule = None
            for pricing_rule in self.pricing_rules.values():
                if pricing_rule.service_type == service_type:
                    rule = pricing_rule
                    break
            
            if rule and performance["transactions"] > 10:  # Enough data
                utilization = performance["transactions"] / 100  # Simplified utilization metric
                
                if utilization > 0.8:  # High demand
                    optimization["optimization_opportunities"].append({
                        "service_type": service_type,
                        "opportunity": "Increase base price",
                        "current_price": rule.base_price,
                        "recommended_price": rule.base_price * 1.1,
                        "expected_revenue_increase": performance["total_revenue"] * 0.08
                    })
                elif utilization < 0.4:  # Low demand
                    optimization["optimization_opportunities"].append({
                        "service_type": service_type,
                        "opportunity": "Decrease base price to stimulate demand",
                        "current_price": rule.base_price,
                        "recommended_price": rule.base_price * 0.9,
                        "expected_demand_increase": "15-20%"
                    })
        
        return optimization
    
    def generate_budget_variance_report(self) -> Dict:
        """Generate budget variance report"""
        current_month = datetime.now().month
        months_elapsed = current_month
        
        report = {
            "budget_period": "Annual",
            "months_elapsed": months_elapsed,
            "variance_analysis": {},
            "alerts": [],
            "forecast": {}
        }
        
        # Calculate actual vs budget for each category
        for category, annual_budget in self.budget_allocations.items():
            # Calculate YTD budget
            ytd_budget = (annual_budget / 12) * months_elapsed
            
            # Calculate actual YTD expenses
            year_start = datetime(datetime.now().year, 1, 1)
            category_expenses = [
                t.amount for t in self.transactions
                if (t.transaction_type == "expense" and 
                    t.category == category and 
                    t.transaction_date >= year_start)
            ]
            ytd_actual = sum(category_expenses)
            
            # Calculate variance
            variance = ytd_actual - ytd_budget
            variance_percentage = (variance / ytd_budget * 100) if ytd_budget > 0 else 0
            
            report["variance_analysis"][category] = {
                "annual_budget": annual_budget,
                "ytd_budget": ytd_budget,
                "ytd_actual": ytd_actual,
                "variance_amount": variance,
                "variance_percentage": round(variance_percentage, 2),
                "status": "over_budget" if variance > 0 else "under_budget"
            }
            
            # Generate alerts for significant variances
            if abs(variance_percentage) > 20:
                report["alerts"].append({
                    "category": category,
                    "type": "budget_variance",
                    "severity": "high" if abs(variance_percentage) > 30 else "medium",
                    "message": f"{category} is {abs(variance_percentage):.1f}% {'over' if variance > 0 else 'under'} budget"
                })
            
            # Forecast year-end spending
            if months_elapsed > 0:
                monthly_avg = ytd_actual / months_elapsed
                year_end_forecast = monthly_avg * 12
                report["forecast"][category] = {
                    "forecasted_annual": year_end_forecast,
                    "budget_annual": annual_budget,
                    "projected_variance": year_end_forecast - annual_budget,
                    "projected_variance_percentage": ((year_end_forecast - annual_budget) / annual_budget * 100) if annual_budget > 0 else 0
                }
        
        return report
    
    def get_financial_kpis(self) -> Dict:
        """Get current financial KPIs"""
        return {
            "kpis": self.kpis,
            "last_updated": datetime.now().isoformat(),
            "summary": {
                "monthly_profit_margin": (self.kpis.get("monthly_profit", 0) / max(self.kpis.get("monthly_revenue", 1), 1)) * 100,
                "yearly_profit_margin": self.kpis.get("profit_margin", 0),
                "break_even_status": "profitable" if self.kpis.get("yearly_profit", 0) > 0 else "loss",
                "transaction_volume": len(self.transactions)
            }
        }