"""
HTML Template Generator with Multiple Color Schemes for Brainstorming Reports
Enhanced with modern, beautiful styling and comprehensive CSS
"""

import re
from typing import Dict, List, Tuple

COLOR_SCHEMES = {
    "Executive Blue": {
        "name": "Executive Blue",
        "description": "Formal, dependable, ideal for reports and corporate materials",
        "primary": "#1e3a8a",
        "secondary": "#2563eb",
        "accent": "#38bdf8",
        "light": "#dbeafe",
        "dark": "#0f172a"
    },
    "Tech Silver": {
        "name": "Tech Silver",
        "description": "Sleek and modern with high contrast — suited for technology or startups",
        "primary": "#1e293b",
        "secondary": "#64748b",
        "accent": "#14b8a6",
        "light": "#e2e8f0",
        "dark": "#0f172a"
    },
    "Creative Sunset": {
        "name": "Creative Sunset",
        "description": "Vibrant and energetic — perfect for creative, marketing, or lifestyle projects",
        "primary": "#ea580c",
        "secondary": "#f97316",
        "accent": "#fde68a",
        "light": "#fff7ed",
        "dark": "#7c2d12"
    },
    "Eco Forest": {
        "name": "Eco Forest",
        "description": "Fresh, natural, and soothing — ideal for sustainability or health content",
        "primary": "#065f46",
        "secondary": "#10b981",
        "accent": "#a7f3d0",
        "light": "#d1fae5",
        "dark": "#064e3b"
    },
    "Royal Violet": {
        "name": "Royal Violet",
        "description": "Elegant and artistic — suitable for luxury, education, or design brands",
        "primary": "#5b21b6",
        "secondary": "#7c3aed",
        "accent": "#c4b5fd",
        "light": "#ede9fe",
        "dark": "#3b0764"
    },
    "Minimal Charcoal": {
        "name": "Minimal Charcoal",
        "description": "Dark, neutral, and balanced — perfect for professional or minimalist themes",
        "primary": "#111827",
        "secondary": "#4b5563",
        "accent": "#e5e7eb",
        "light": "#f9fafb",
        "dark": "#030712"
    }
}

def _hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def _get_luminance(r: int, g: int, b: int) -> float:
    """Calculate relative luminance according to WCAG."""
    def normalize(val: int) -> float:
        val = val / 255.0
        return val / 12.92 if val <= 0.03928 else ((val + 0.055) / 1.055) ** 2.4
    r, g, b = normalize(r), normalize(g), normalize(b)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def _is_dark_color(color: str) -> bool:
    """Determine if a color is dark (for text on light backgrounds)."""
    rgb = _hex_to_rgb(color)
    luminance = _get_luminance(*rgb)
    return luminance < 0.5

def _get_text_color_for_background(bg_color: str, light_text: str = "#ffffff", dark_text: str = "#0f172a") -> str:
    """Get appropriate text color for a given background."""
    rgb = _hex_to_rgb(bg_color)
    luminance = _get_luminance(*rgb)
    return dark_text if luminance > 0.5 else light_text

def create_html_template_with_colors(scheme_name: str = "Tech Silver") -> str:
    """Create HTML template with the specified color scheme and modern styling."""
    
    # Get the color scheme
    colors = COLOR_SCHEMES.get(scheme_name, COLOR_SCHEMES["Tech Silver"])
    
    primary = colors["primary"]
    secondary = colors["secondary"]
    accent = colors["accent"]
    light = colors["light"]
    dark = colors["dark"]
    
    # Determine text colors based on background luminance
    # Main content is on white/light backgrounds, so always use dark text
    text_color_primary = dark  # Always dark for light backgrounds
    text_color_secondary = "#0f172a"  # Very dark for maximum readability
    
    # For colored text on light backgrounds, ensure dark enough color
    # If primary/secondary are too light, use darker version
    primary_text = primary if _is_dark_color(primary) else dark
    secondary_text = secondary if _is_dark_color(secondary) else dark
    
    # Header has dark gradient background, so needs light text
    header_text_color = "#ffffff"  # White for dark gradient headers
    
    # Create gradient variations
    primary_to_secondary = f"linear-gradient(135deg, {primary} 0%, {secondary} 100%, {primary} 0%)"
    accent_gradient = f"linear-gradient(135deg, {accent}15 0%, {secondary}10 100%)"
    
    return f"""
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        :root {{
            --primary-color: {primary};
            --secondary-color: {secondary};
            --accent-color: {accent};
            --text-color: {text_color_secondary};
            --text-secondary: {text_color_secondary};
            --muted: {text_color_secondary};
            --bg-color: #ffffff;
            --light-bg: {light};
            --border-color: rgba(0, 0, 0, 0.08);
        }}
        
        html {{
            height: 100%;
            background: linear-gradient(135deg, {light} 0%, #ffffff 50%, {accent}05 100%);
            background-attachment: fixed;
            overflow-x: hidden;
        }}
        
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.8;
            color: {text_color_secondary};
            min-height: 100%;
            padding: 40px 20px;
            background: transparent;
            overflow-x: hidden;
            max-width: 100vw;
        }}
        
        .container {{
            max-width: 1100px;
            width: 100%;
            margin: 0 auto;
            background: white;
            border-radius: 24px;
            box-shadow: 0 25px 70px rgba(0, 0, 0, 0.08), 0 10px 30px rgba(0, 0, 0, 0.04);
            overflow: hidden;
            animation: slideUp 0.8s ease-out;
            box-sizing: border-box;
            position: relative;
        }}
        
        @keyframes slideUp {{
            from {{ 
                opacity: 0;
                transform: translateY(30px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        .header {{
            background: {primary_to_secondary};
            color: {header_text_color};
            padding: 80px 50px;
            text-align: center;
            position: relative;
            overflow: hidden;
            box-sizing: border-box;
            width: 100%;
            max-width: 100%;
        }}
        
        .header::before {{
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%);
            animation: drift 25s ease-in-out infinite;
        }}
        
        .header::after {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml,<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg"><circle cx="50" cy="50" r="2" fill="white" opacity="0.1"/></svg>') repeat;
            opacity: 0.4;
        }}
        
        @keyframes drift {{
            0%, 100% {{ transform: translate(0, 0) rotate(0deg); }}
            50% {{ transform: translate(20px, 20px) rotate(180deg); }}
        }}
        
        .header h1 {{
            font-size: 3.2em;
            font-weight: 900;
            margin-bottom: 15px;
            position: relative;
            z-index: 1;
            letter-spacing: -0.02em;
            text-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }}
        
        .header .subtitle {{
            font-size: 1.3em;
            opacity: 0.95;
            position: relative;
            z-index: 1;
            font-weight: 400;
            max-width: 700px;
            margin: 0 auto;
            line-height: 1.6;
        }}
        
        .content {{
            padding: 60px 50px;
            overflow-x: hidden;
            overflow-y: visible;
            box-sizing: border-box;
            width: 100%;
            max-width: 100%;
            color: {text_color_secondary};
        }}
        
        /* Ensure content area text elements use dark color */
        .content p,
        .content li,
        .content td,
        .content th,
        .content span:not(.header):not(.metric-card) {{
            color: {text_color_secondary};
        }}
        
        /* Ensure sections and content elements are contained */
        section {{
            box-sizing: border-box;
            max-width: 100%;
            overflow-wrap: break-word;
        }}
        
        /* Prevent media and large elements from overflowing container */
        .container img,
        .container video,
        .container iframe,
        .container table {{
            max-width: 100%;
            height: auto;
        }}
        
        /* Ensure text elements wrap properly */
        p, li, td, th {{
            overflow-wrap: break-word;
            word-wrap: break-word;
            hyphens: auto;
        }}
        
        /* Typography */
        h1 {{
            color: {primary_text};
            font-size: 2.5em;
            font-weight: 800;
            margin: 50px 0 25px;
            padding-bottom: 15px;
            border-bottom: 4px solid;
            border-image: {primary_to_secondary} 1;
            position: relative;
        }}
        
        h1::after {{
            content: '';
            position: absolute;
            bottom: -4px;
            left: 0;
            width: 80px;
            height: 4px;
            background: {accent};
            border-radius: 2px;
        }}
        
        h2 {{
            color: {primary_text};
            font-size: 1.9em;
            font-weight: 700;
            margin: 40px 0 20px;
            padding-left: 20px;
            border-left: 5px solid {secondary};
            position: relative;
        }}
        
        h3 {{
            color: {secondary_text};
            font-size: 1.5em;
            font-weight: 600;
            margin: 30px 0 15px;
        }}
        
        h4 {{
            color: {primary_text};
            font-size: 1.2em;
            font-weight: 600;
            margin: 25px 0 12px;
        }}
        
        p {{
            margin: 18px 0;
            color: {text_color_secondary};
            font-size: 1.05em;
            line-height: 1.8;
            font-weight: 400;
        }}
        
        strong {{
            color: {primary_text};
            font-weight: 600;
        }}
        
        /* Lists */
        ul, ol {{
            margin: 20px 0 20px 30px;
        }}
        
        li {{
            margin: 12px 0;
            line-height: 1.8;
            color: {text_color_secondary};
            font-weight: 400;
        }}
        
        ul li::marker {{
            color: {secondary_text};
        }}
        
        /* Cards and Visual Elements */
        .highlight-box {{
            background: linear-gradient(135deg, {accent}15 0%, {secondary}10 100%);
            border-left: 5px solid {secondary};
            padding: 30px;
            margin: 30px 0;
            border-radius: 16px;
            position: relative;
            overflow: hidden;
        }}
        
        .highlight-box p,
        .highlight-box strong {{
            color: {text_color_secondary};
            font-weight: 500;
        }}
        
        .highlight-box strong {{
            color: {primary_text};
            font-weight: 700;
        }}
        
        .highlight-box::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 5px;
            height: 100%;
            background: {primary_to_secondary};
        }}
        
        .insight-card {{
            background: linear-gradient(135deg, {light} 0%, #ffffff 100%);
            border: 2px solid var(--border-color);
            border-radius: 16px;
            padding: 30px;
            margin: 25px 0;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
        }}
        
        .insight-card p {{
            color: {text_color_secondary};
            font-weight: 400;
        }}
        
        .insight-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: {primary_to_secondary};
            transform: scaleX(0);
            transition: transform 0.4s;
        }}
        
        .insight-card:hover {{
            border-color: {secondary};
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
            transform: translateY(-4px);
        }}
        
        .insight-card:hover::before {{
            transform: scaleX(1);
        }}
        
        .metric-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 25px;
            margin: 40px 0;
            overflow-x: hidden;
        }}
        
        .metric-card {{
            background: {primary_to_secondary};
            color: white;
            padding: 35px;
            border-radius: 20px;
            text-align: center;
            position: relative;
            overflow: hidden;
            transition: all 0.4s ease;
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
        }}
        
        .metric-card::before {{
            content: '';
            position: absolute;
            top: -50%;
            right: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.2) 0%, transparent 70%);
            animation: pulse 3s ease-in-out infinite;
        }}
        
        .metric-card:hover {{
            transform: translateY(-8px) scale(1.02);
            box-shadow: 0 15px 50px rgba(0, 0, 0, 0.2);
        }}
        
        .metric-value {{
            font-size: 3em;
            font-weight: 900;
            margin: 15px 0;
            position: relative;
            z-index: 1;
        }}
        
        .metric-label {{
            font-size: 0.95em;
            opacity: 0.95;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            font-weight: 600;
            position: relative;
            z-index: 1;
        }}
        
        .section-separator {{
            height: 4px;
            background: {primary_to_secondary};
            margin: 60px 0;
            border-radius: 2px;
            position: relative;
            overflow: hidden;
        }}
        
        .section-separator::after {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 100%;
            background: {accent};
            animation: shimmer 2s ease-in-out infinite;
        }}
        
        @keyframes shimmer {{
            0%, 100% {{ transform: translateX(-100%); }}
            50% {{ transform: translateX(100%); }}
        }}
        
        .quote-box {{
            background: linear-gradient(135deg, {accent}20 0%, {light} 100%);
            border-left: 5px solid {secondary};
            padding: 30px;
            margin: 35px 0;
            border-radius: 12px;
            font-style: italic;
            font-size: 1.15em;
            color: {text_color_secondary};
            position: relative;
            font-weight: 500;
        }}
        
        .quote-box::before {{
            content: '"';
            position: absolute;
            top: 15px;
            left: 15px;
            font-size: 4em;
            color: {primary_text};
            opacity: 0.1;
            line-height: 1;
        }}
        
        /* Code blocks */
        code {{
            background: {light};
            padding: 4px 10px;
            border-radius: 6px;
            font-family: 'Fira Code', 'Courier New', monospace;
            font-size: 0.9em;
            color: {primary_text};
            border: 1px solid var(--border-color);
        }}
        
        pre {{
            background: {light};
            padding: 25px;
            border-radius: 12px;
            overflow-x: auto;
            border-left: 5px solid {secondary};
            margin: 25px 0;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        }}
        
        pre code {{
            background: none;
            padding: 0;
            border: none;
        }}
        
        /* Citations */
        sup a {{
            color: {secondary_text};
            text-decoration: none;
            font-weight: 600;
            padding: 2px 4px;
        }}
        
        sup a:hover {{
            color: {primary_text};
            text-decoration: underline;
        }}
        
        #references {{
            margin-top: 60px;
            padding-top: 30px;
            border-top: 2px solid {primary};
        }}
        
        #references h2 {{
            color: {primary_text};
            margin-bottom: 30px;
        }}
        
        #references ol {{
            list-style: none;
            counter-reset: ref-counter;
        }}
        
        #references ol li {{
            counter-increment: ref-counter;
            margin: 15px 0;
            padding-left: 40px;
            position: relative;
            color: {text_color_secondary};
            line-height: 1.6;
        }}
        
        #references ol li::before {{
            content: '[' counter(ref-counter) ']';
            position: absolute;
            left: 0;
            color: {secondary_text};
            font-weight: 700;
        }}
        
        #references ol li a {{
            color: {primary_text};
            text-decoration: none;
        }}
        
        #references ol li a:hover {{
            text-decoration: underline;
        }}
        
        /* Footer */
        .footer {{
            background: linear-gradient(135deg, {light} 0%, #f8fafc 100%);
            padding: 40px 50px;
            text-align: center;
            color: {text_color_secondary};
            border-top: 2px solid var(--border-color);
            box-sizing: border-box;
            width: 100%;
            max-width: 100%;
        }}
        
        /* Responsive Design */
        @media (max-width: 768px) {{
            body {{
                padding: 20px 10px;
            }}
            
            .container {{
                max-width: 100%;
                margin: 0;
                border-radius: 16px;
            }}
            
            .header {{
                padding: 50px 30px;
            }}
            
            .header h1 {{
                font-size: 2em;
            }}
            
            .header .subtitle {{
                font-size: 1.1em;
            }}
            
            .content {{
                padding: 40px 30px;
            }}
            
            h1 {{
                font-size: 1.8em;
            }}
            
            h2 {{
                font-size: 1.5em;
            }}
            
            .metric-grid {{
                grid-template-columns: 1fr;
            }}
        }}
        
        @media (max-width: 480px) {{
            body {{
                padding: 10px 5px;
            }}
            
            .container {{
                border-radius: 12px;
                margin: 0;
                max-width: 100%;
            }}
            
            .header {{
                padding: 40px 20px;
            }}
            
            .header h1 {{
                font-size: 1.6em;
            }}
            
            .content {{
                padding: 30px 20px;
            }}
            
            .metric-grid {{
                gap: 15px;
            }}
            
            .metric-card {{
                padding: 25px;
            }}
        }}
    </style>
    """

def get_scheme_info(scheme_name: str) -> dict:
    """Get information about a specific color scheme."""
    return COLOR_SCHEMES.get(scheme_name, COLOR_SCHEMES["Tech Silver"])

def list_all_schemes() -> dict:
    """List all available color schemes."""
    return COLOR_SCHEMES
