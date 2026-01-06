"""
Question Router
Determines which dimensions to prioritize based on context
"""
from typing import List


class QuestionRouter:
    """Determines which dimensions to prioritize based on context"""
    
    INDUSTRY_DIMENSION_MAP = {
        "SaaS": ["Pricing", "Target Audience", "Competition", "Product", "Business Model", "Marketing"],
        "Software": ["Pricing", "Target Audience", "Competition", "Product", "Business Model", "Marketing"],
        "E-commerce": ["Pricing", "Target Audience", "Distribution", "Competition", "Marketing", "Operations"],
        "Retail": ["Pricing", "Target Audience", "Distribution", "Competition", "Marketing", "Product"],
        "Consumer Goods": ["Pricing", "Target Audience", "Distribution", "Product", "Competition", "Marketing"],
        "B2B Services": ["Target Audience", "Pricing", "Competition", "Business Model", "Marketing", "Operations"],
        "Healthcare": ["Market Landscape", "Product", "Target Audience", "Pricing", "Distribution", "Competition"],
        "Education": ["Target Audience", "Pricing", "Product", "Business Model", "Marketing", "Competition"],
        "Food & Beverage": ["Product", "Pricing", "Distribution", "Target Audience", "Market Landscape", "Marketing"],
        "Technology Hardware": ["Product", "Pricing", "Distribution", "Competition", "Target Audience", "Operations"],
        "Real Estate": ["Market Landscape", "Pricing", "Target Audience", "Competition", "Distribution", "Marketing"],
        "Financial Services": ["Market Landscape", "Target Audience", "Competition", "Pricing", "Business Model", "Marketing"],
        "Manufacturing": ["Product", "Operations", "Pricing", "Distribution", "Target Audience", "Competition"]
    }
    
    RESEARCH_GOAL_PRIORITY = {
        "feasibility": ["Market Landscape", "Competition", "Target Audience", "Business Model", "Pricing", "Operations"],
        "pricing": ["Pricing", "Competition", "Target Audience", "Business Model", "Market Landscape", "Product"],
        "demand": ["Target Audience", "Market Landscape", "Competition", "Product", "Pricing", "Marketing"],
        "positioning": ["Competition", "Target Audience", "Marketing", "Product", "Pricing", "Market Landscape"],
        "launch": ["Distribution", "Marketing", "Pricing", "Product", "Target Audience", "Operations"],
        "validation": ["Target Audience", "Market Landscape", "Competition", "Product", "Pricing", "Business Model"]
    }
    
    @staticmethod
    def get_priority_dimensions(industry: str, research_goal: str) -> List[str]:
        """
        Returns ordered list of dimensions to focus on
        
        Args:
            industry: Industry/category of the product
            research_goal: Primary research objective
            
        Returns:
            List of prioritized dimension names
        """
        
        # Default dimensions
        default_dims = ["Pricing", "Target Audience", "Competition", "Distribution", "Product", "Market Landscape"]
        
        # Get industry-specific dimensions
        industry_dims = None
        for key in QuestionRouter.INDUSTRY_DIMENSION_MAP.keys():
            if key.lower() in industry.lower():
                industry_dims = QuestionRouter.INDUSTRY_DIMENSION_MAP[key]
                break
        
        if not industry_dims:
            industry_dims = default_dims
        
        # Get goal-specific priorities
        goal_dims = QuestionRouter.RESEARCH_GOAL_PRIORITY.get(
            research_goal.lower(),
            default_dims
        )
        
        # Merge with goal priorities taking precedence
        prioritized = goal_dims[:3]  # Top 3 from goal
        prioritized += [d for d in industry_dims if d not in prioritized][:3]  # Top 3 from industry
        
        # Fill remaining with standard dimensions
        all_dimensions = [
            "Pricing", "Target Audience", "Competition", "Distribution", 
            "Product", "Market Landscape", "Business Model", "Marketing",
            "Operations", "Customer Behavior"
        ]
        
        for dim in all_dimensions:
            if dim not in prioritized and len(prioritized) < 8:
                prioritized.append(dim)
        
        return prioritized