"""
Utility functions and helper classes for the NetzDefender Demo.
This module contains shared functionality used across the demo application.
"""
import random
import re
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional, Union
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AttackPattern:
    """Represents an attack pattern with metadata and detection rules."""
    
    def __init__(self, name: str, description: str, severity: float, 
                 patterns: List[Tuple[str, float]], examples: List[str] = None):
        """
        Initialize an attack pattern.
        
        Args:
            name: Name of the attack pattern (e.g., 'SQL Injection')
            description: Description of the attack pattern
            severity: Base severity score (0.0 to 1.0)
            patterns: List of (regex_pattern, weight) tuples
            examples: Example attack strings (optional)
        """
        self.name = name
        self.description = description
        self.severity = min(1.0, max(0.0, severity))
        self.patterns = patterns
        self.examples = examples or []
        
        # Compile regex patterns for better performance
        self.compiled_patterns = []
        for pattern, weight in patterns:
            try:
                compiled = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
                self.compiled_patterns.append((compiled, weight))
            except re.error as e:
                logger.warning(f"Invalid regex pattern for {name}: {pattern} - {str(e)}")
    
    def match(self, text: str) -> Tuple[bool, float, List[Dict]]:
        """
        Check if the given text matches this attack pattern.
        
        Args:
            text: Text to check for attack patterns
            
        Returns:
            Tuple of (is_match, confidence, matches) where:
            - is_match: True if any pattern matches
            - confidence: Confidence score (0.0 to 1.0)
            - matches: List of match details
        """
        if not text or not isinstance(text, str):
            return False, 0.0, []
            
        matches = []
        total_weight = 0.0
        
        for pattern, weight in self.compiled_patterns:
            try:
                for match in pattern.finditer(text):
                    matches.append({
                        'pattern': pattern.pattern,
                        'match': match.group(0),
                        'start': match.start(),
                        'end': match.end(),
                        'weight': weight
                    })
                    total_weight += weight
            except Exception as e:
                logger.error(f"Error matching pattern {pattern.pattern}: {str(e)}")
        
        if not matches:
            return False, 0.0, []
            
        # Calculate confidence based on matched patterns and their weights
        confidence = min(1.0, total_weight * self.severity)
        return True, confidence, matches


class RequestSimulator:
    """Simulates HTTP requests with various attack patterns for testing."""
    
    def __init__(self):
        self.rng = random.Random(42)  # Fixed seed for reproducibility
        
        # Common user agents for realistic simulation
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
            'python-requests/2.25.1',
            'curl/7.68.0'
        ]
        
        # Common HTTP methods
        self.http_methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']
        
        # Common file extensions
        self.file_extensions = [
            '.php', '.html', '.js', '.css', '.jpg', '.png', '.gif', 
            '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.log'
        ]
        
        # Common paths for web applications
        self.common_paths = [
            '', '/', '/index', '/home', '/login', '/admin', '/dashboard',
            '/api', '/api/v1', '/api/v2', '/wp-admin', '/wp-login.php',
            '/api/users', '/api/products', '/api/orders'
        ]
        
        # IP address pools for realistic simulation
        self.ip_pools = {
            'internal': ['10.0.0.{}', '192.168.1.{}', '172.16.0.{}', '192.168.0.{}'],
            'public': [
                '1.1.1.{}', '8.8.8.{}', '8.8.4.{}', '142.250.190.{}',
                '104.16.85.{}', '104.16.86.{}', '104.16.87.{}', '104.16.88.{}', '104.16.89.{}'
            ]
        }
    
    def random_ip(self, ip_type: str = 'any') -> str:
        """Generate a random IP address.
        
        Args:
            ip_type: 'internal', 'public', or 'any'
            
        Returns:
            Random IP address as string
        """
        if ip_type == 'internal' or (ip_type == 'any' and self.rng.random() < 0.3):
            pool = self.rng.choice(self.ip_pools['internal'])
        else:
            pool = self.rng.choice(self.ip_pools['public'])
        
        return pool.format(self.rng.randint(1, 254))
    
    def random_user_agent(self) -> str:
        """Return a random user agent string."""
        return self.rng.choice(self.user_agents)
    
    def random_http_method(self) -> str:
        """Return a random HTTP method."""
        return self.rng.choice(self.http_methods)
    
    def random_path(self) -> str:
        """Generate a random URL path."""
        path = self.rng.choice(self.common_paths)
        
        # Sometimes add a file extension
        if self.rng.random() < 0.3:  # 30% chance
            path += self.rng.choice(self.file_extensions)
        
        # Sometimes add query parameters
        if self.rng.random() < 0.5:  # 50% chance
            params = []
            for _ in range(self.rng.randint(1, 4)):
                param = f"param{self.rng.randint(1, 10)}"
                value = f"value{self.rng.randint(1, 100)}"
                params.append(f"{param}={value}")
            path += "?" + "&".join(params)
        
        return path
    
    def random_timestamp(self, days_back: int = 30) -> str:
        """Generate a random ISO timestamp within the last N days."""
        now = datetime.now()
        random_seconds = self.rng.randint(0, days_back * 24 * 60 * 60)
        random_time = now - datetime.timedelta(seconds=random_seconds)
        return random_time.isoformat()


def setup_logging(level=logging.INFO):
    """Configure logging for the application."""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('netzdefender_demo.log')
        ]
    )
    return logging.getLogger(__name__)


def validate_ip_address(ip: str) -> bool:
    """Validate if the given string is a valid IP address."""
    try:
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        return all(0 <= int(part) < 256 for part in parts)
    except (ValueError, AttributeError):
        return False


def is_valid_url(url: str) -> bool:
    """
    Check if the given string is a valid URL.
    
    Args:
        url: The URL string to validate
        
    Returns:
        bool: True if the URL is valid, False otherwise
    """
    if not url or not isinstance(url, str):
        return False
    
    # Basic URL pattern matching
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
        r'(?::\d+)?'  # port
        r'(?:/?|[/?]\S+)$', 
        re.IGNORECASE
    )
    
    return bool(url_pattern.match(url))


def sanitize_input(input_str: str, max_length: int = 500) -> str:
    """
    Sanitize and truncate user input to prevent injection attacks.
    
    Args:
        input_str: Input string to sanitize
        max_length: Maximum allowed length (truncate if longer)
        
    Returns:
        Sanitized string
    """
    if not input_str or not isinstance(input_str, str):
        return ""
    
    # Remove null bytes and control characters
    sanitized = "".join(char for char in input_str if ord(char) >= 32 or char in "\t\n\r")
    
    # Truncate to max length
    if max_length > 0 and len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."
    
    return sanitized


# Example usage
if __name__ == "__main__":
    # Example of using the AttackPattern class
    xss_pattern = AttackPattern(
        name="XSS",
        description="Cross-Site Scripting attack",
        severity=0.8,
        patterns=[
            (r"<script[^>]*>[\s\S]*?</script>", 0.9),
            (r"javascript:", 0.7),
            (r"on\w+\s*=\s*[\"']?[^\"'>]*[\"']?", 0.8)
        ],
        examples=[
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert(1)>",
            "javascript:alert('XSS')"
        ]
    )
    
    # Test the pattern
    test_input = "<script>alert('test')</script>"
    is_match, confidence, matches = xss_pattern.match(test_input)
    print(f"Match: {is_match}, Confidence: {confidence:.2f}")
    print(f"Matches: {matches}")
    
    # Example of using the RequestSimulator
    simulator = RequestSimulator()
    print(f"Random IP: {simulator.random_ip()}")
    print(f"Random User-Agent: {simulator.random_user_agent()}")
    print(f"Random Path: {simulator.random_path()}")
